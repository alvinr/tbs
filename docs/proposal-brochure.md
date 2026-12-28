<!-- SPDX-License-Identifier: AGPL-3.0-only -->
<!-- © 2026 Alvin Richards -->
<!-- Source of the proposal edition PDF only (generate_brochure.py --edition proposal); not a page of the site. Each level-1
     heading is a chapter. `proposal:section FILE | HEADING` pulls that section from another report and
     `proposal:value FILE | KEY` pulls one injected value, both at build time, so nothing here is a second copy. -->

# The Project

## A camera the size of a shipping container

A standard shipping container sits in a field. Inside, an <!-- BEGIN fact:image_area_sqft -->86<!-- END fact:image_area_sqft -->-square-foot cyanotype image is forming. The people who made it will wade into the image to develop it.

The container is a camera.

The Big Shoebox is a pinhole camera built inside a standard 20-foot shipping container. Light enters through a hole <!-- BEGIN fact:pinhole_diameter_mm -->2.15<!-- END fact:pinhole_diameter_mm -->mm across in one long wall, crosses the width of the container, and forms an image on cotton muslin stretched along the opposite wall. The image is <!-- BEGIN fact:film_plane_width_ftin -->13'7"<!-- END fact:film_plane_width_ftin --> wide and <!-- BEGIN fact:film_plane_height_ftin -->6'4"<!-- END fact:film_plane_height_ftin --> tall: about <!-- BEGIN fact:image_area_sqft -->86<!-- END fact:image_area_sqft --> square feet of fabric, exposed in one piece.

The picture is a cyanotype. The muslin is coated with iron salts, exposed for 30 to 45 minutes in full sun, and developed in water inside the camera. The container is camera, darkroom and transport case in one. It carries its own water and makes its own power, so it can work where there is neither.

It is the largest portable example we have found, measured by the picture it makes.

![The whole camera, with the near walls removed. The scene is on the left; the image forms, upside down, on the muslin along the far wall.](proposal-1-whole-camera.jpg "full")

## Where it stands among room-sized cameras

Artists have built room-sized cameras before, and this project learns from them.

| Camera | What it is | Can it travel? |
|---|---|---|
| [The Great Picture](https://en.wikipedia.org/wiki/The_Great_Picture) (2006) | An aircraft hangar turned into a pinhole camera for one very large photograph | No |
| [Liminal Camera](https://massmoca.org/event/liminal-camera/) | A 20-foot container camera and darkroom carried on a truck | Yes |
| [Cameratruck](https://coolhunting.com/tech/cameratruck/) | A delivery van turned into a camera | Yes |
| **The Big Shoebox** | A 20-foot container with a <!-- BEGIN fact:film_plane_width_ftin -->13'7"<!-- END fact:film_plane_width_ftin --> × <!-- BEGIN fact:film_plane_height_ftin -->6'4"<!-- END fact:film_plane_height_ftin --> picture and a film plane that tilts and swings | Yes |

The Big Shoebox keeps the mobility of the last two and makes a larger picture than the published print sizes we found for either. It also adds something we found in no description of the three: a film plane that moves. Tilting or swinging the whole <!-- BEGIN fact:film_plane_width_feet -->14<!-- END fact:film_plane_width_feet -->-foot sheet of fabric changes the perspective of the picture as it is being made.

## Where the project is now

The design is complete in outline and detailed enough to price: every part is listed with a size and a cost, and every mechanism has drawings and a 3D model. Nothing has been built yet. The container has not been bought, so its real interior still has to be measured, and some dimensions will change when it is.

Three pieces of work are open and are named here so that a reader can weigh them:

- The shutter plate that covers the pinhole from outside is still to be designed.
- The steel post that carries the swinging light-trap door needs a structural engineer's approval before it is made.
- The sensitizer strength will be settled by trials on fabric. The budget covers the likely range.

## Artistic vision

<!-- proposal:section funding-proposal.md | 4. Artistic Vision -->

## The artist

<!-- proposal:section funding-proposal.md | 9. Artist Statement / Bio -->

<!-- brochure:pagebreak -->

## Who will see it

Each deployment is a public event. The container is set down on site, and visitors can watch or take part in coating, exposure and development. Local schools, photography programs and community groups near each site will be invited.

- **Three public deployments** in the funded period, in distinct settings: landscape, urban and architectural.
- **An edition of 50 prints** on cotton muslin, each about <!-- BEGIN fact:film_plane_width_ftin -->13'7"<!-- END fact:film_plane_width_ftin --> × <!-- BEGIN fact:film_plane_height_ftin -->6'4"<!-- END fact:film_plane_height_ftin -->, numbered and signed, with the full record of its exposure.
- **An exhibition** of the prints with the documentation of how they were made.
- **Workshops** at each site on optics, cyanotype chemistry and large-format process. A cardboard-box camera at about quarter scale, designed for classrooms, shows the same geometry on a table top.
- **An open design.** Every drawing, calculation and parts list is published at [thebigshoebox.org](https://thebigshoebox.org/) under the GNU AGPLv3 license. Anyone may build a camera from it, and must share the changes they make.

## A twelve-month plan

<!-- proposal:section funding-proposal.md | 7. Timeline -->

# How the Camera Sees

## A hole instead of a lens

Light travels in straight lines. Each point in the scene sends a narrow cone of light through the hole, and that cone lands as a small spot on the opposite wall. Every point lands in a different place, so together the spots form a picture: upside down and reversed left to right, but true to the geometry of the scene.

There is no glass, so nothing is focused. Near and far record together, and straight lines stay straight. The physicist Matt Young called the pinhole "a useful and practical device which offers freedom from distortion and virtually infinite depth of field" ([Young, *Applied Optics*, 1971](https://doi.org/10.1364/AO.10.002763)).

## Choosing the hole

Two effects pull against each other. A large hole lets neighboring points overlap, which blurs the picture. A very small hole makes light spread as a wave, which blurs it too. Lord Rayleigh worked out the best size between them in 1891: d = 1.9 × √(f × λ), where f is the distance to the film and λ the wavelength of light ([Rayleigh, *Philosophical Magazine*](https://www.tandfonline.com/loi/tphm18)).

At this camera's focal length the formula gives <!-- BEGIN fact:pinhole_rayleigh_mm -->2.11<!-- END fact:pinhole_rayleigh_mm -->mm. The hole is <!-- BEGIN fact:pinhole_diameter_mm -->2.15<!-- END fact:pinhole_diameter_mm -->mm, within 2% of it, laser-drilled in stainless steel.

| Optical property | Value | What it means |
|---|---|---|
| Focal length | <!-- BEGIN fact:focal_length_mm -->2,238<!-- END fact:focal_length_mm -->mm | The width of the container sets it |
| Pinhole | <!-- BEGIN fact:pinhole_diameter_mm -->2.15<!-- END fact:pinhole_diameter_mm -->mm | The best size for this distance |
| f-number | f/<!-- BEGIN fact:f_number -->1041<!-- END fact:f_number --> | Very little light, so exposures are long |
| Picture | <!-- BEGIN fact:film_plane_width_mm -->4,134<!-- END fact:film_plane_width_mm --> × <!-- BEGIN fact:film_plane_height_mm -->1,933<!-- END fact:film_plane_height_mm -->mm | <!-- BEGIN fact:film_plane_width_ftin -->13'7"<!-- END fact:film_plane_width_ftin --> × <!-- BEGIN fact:film_plane_height_ftin -->6'4"<!-- END fact:film_plane_height_ftin --> |
| Field of view | <!-- BEGIN fact:fov_h_deg -->85<!-- END fact:fov_h_deg -->° wide, <!-- BEGIN fact:fov_v_deg -->47<!-- END fact:fov_v_deg -->° high | A wide-angle view |
| Finest detail on the film | <!-- BEGIN fact:pinhole_resolution_mm -->0.86<!-- END fact:pinhole_resolution_mm -->mm | Looks sharp from <!-- BEGIN fact:pinhole_sharp_view_m -->3<!-- END fact:pinhole_sharp_view_m --> meters away |

A print this size is seen from several meters away, where the eye cannot resolve more than the pinhole records. Up close, the picture softens into the weave of the cloth.

## Why the picture is made sideways

A container could be used end to end, with the hole in a short wall. That gives a narrow, telephoto view, a picture under eight feet wide and very long exposures. The Big Shoebox works across the short dimension instead. The hole is in one long wall and the film runs along the other. The picture is wider, the view is wider, and the shorter distance brings the exposure down to something a person can stand beside and wait for.

## Time

At f/<!-- BEGIN fact:f_number -->1041<!-- END fact:f_number --> a cyanotype on muslin needs about 30 to 45 minutes in full sun. The sensitizer is Mike Ware's [New Cyanotype](https://www.mikeware.co.uk/mikeware/New_Cyanotype_Process.html), which is several times faster than the nineteenth-century formula. Silver photographic materials lose sensitivity in long exposures; the iron process shows no such loss in practice, which keeps an exposure this large within one session.

| Light | Baseline time multiplied by |
|---|---|
| Full direct sun | 1 |
| Thin haze | 1.5 |
| Broken cloud | 2 |
| Early morning or late afternoon | 2 |
| Heavy overcast | 4 |

## Moving the film instead of the lens

In a view camera the photographer tilts the lens board and the film to control perspective. Here, tilting the board that holds the pinhole would do nothing: a pinhole is a single point, and turning the plate around a point does not move the point. All the control is in the film.

The muslin is held on a flat, rigid panel that can be tilted (top toward the pinhole, bottom away, or the reverse) up to <!-- BEGIN fact:film_plane_max_tilt -->40<!-- END fact:film_plane_max_tilt -->°, or swung (one side toward the pinhole, the other away) up to <!-- BEGIN fact:film_plane_max_swing -->28<!-- END fact:film_plane_max_swing -->°. Where the film sits nearer the hole, the picture is compressed. Where it sits farther away, the picture is stretched. Tilt makes verticals converge or spread; swing makes one side of the picture loom over the other.

This is a compositional tool. The photographer decides the shape of the world in the picture before the exposure begins, by sliding four corners along four rails and locking them. Nothing is corrected or altered afterward.

Tilt and swing can also be combined, within the length of the rails: at the full <!-- BEGIN fact:film_plane_max_tilt -->40<!-- END fact:film_plane_max_tilt -->° tilt there is room for <!-- BEGIN fact:film_plane_max_swing_at_full_tilt -->17<!-- END fact:film_plane_max_swing_at_full_tilt -->° of swing, and at the full <!-- BEGIN fact:film_plane_max_swing -->28<!-- END fact:film_plane_max_swing -->° swing there is room for <!-- BEGIN fact:film_plane_max_tilt_at_full_swing -->7<!-- END fact:film_plane_max_tilt_at_full_swing -->° of tilt.

## Seven positions of the film

The next page shows the film moving inside the camera: swung, tilted, and both together. The pages after it show what the film records in seven positions, from flat to the limit of the rails.

![Swing, tilt, and both together. Below each pose is the picture it would record of the same scene.](proposal-3-swing-and-tilt.jpg "full")

<!-- brochure:pagebreak -->

Each picture was calculated by tracing light from the scene through the pinhole to the film. On the left is a flat checkered wall eight meters away. On the right is a street with two figures standing in it. The pictures are upside down, as the film records them.

![Film flat against the back wall. Nothing is distorted; this is the reference.](film-plane-distortion-r0.png)

![Film flat at half depth. The geometry is the same, but the view is wider and the exposure shorter.](film-plane-distortion-r1.png)

![A mild tilt. Vertical lines begin to converge.](film-plane-distortion-r2.png)

![Full tilt. The lines of the street lean together and the figure at the side leans with them.](film-plane-distortion-r3.png)

![A mild swing. One side of the picture begins to grow.](film-plane-distortion-r4.png)

![Full swing. One side is compressed and the other stretched, so the two figures no longer match in size.](film-plane-distortion-r5.png)

![Tilt and swing together, at the limit of the rails. No two lines of the grid stay parallel.](film-plane-distortion-r6.png)

## How large things appear

Because the camera is so deep, its pictures are large in a way that is unusual for photography. Someone standing <!-- proposal:value subject-composition-report.md | optics:sc-1to1 --> from the pinhole appears on the cloth at life size. Closer than that they are larger than life, and softer. At ten meters the picture takes in a scene more than sixty feet wide.

<!-- proposal:table subject-composition-report.md | optics:sc-scene -->

The film can also slide forward, toward the pinhole, while staying flat. The picture then takes in more of the scene, becomes smaller and brighter, and loses some detail. This works like the zoom of a lens, with the whole wall of the camera moving instead of a ring on a barrel.

## What the long exposure does

Over half an hour, anything that moves disappears or smears. Clouds and water turn smooth. Traffic and walkers leave no trace, and a street appears deserted. Someone who stands still for part of the time remains as a ghost. The subject has to stay, and so does the photographer.

For a subject to look sharp in the finished print it should stand at least <!-- proposal:value operating-manual.md | optics:op-min --> from the camera. Closer subjects still record, larger and softer. The full distances are in [Subject Composition](subject-composition-report.md).

# The Design

## The whole layout

The light inside the camera forms a cone: a point at the pinhole, as wide as the film at the far wall. Anything standing in that cone would leave a shadow in the picture. The layout follows one rule: keep the cone clear and put everything else outside it.

![Section along the length of the camera, looking from the pinhole wall toward the film.](proposal-2-lengthwise-section.jpg "full")

| Zone | What it holds |
|---|---|
| Cargo-door end | The light-trap door, the way in and out |
| Pinhole wall | The pinhole, the power panel, the water filters, the chemistry shelf |
| Middle | The light cone; below it, the washing tray and the walkway |
| Closed end | Four water tanks and the pumps |

The container itself is ordinary: a standard 20-foot unit, 8 feet 6 inches tall, welded steel, sold used at depots across the country. It is strong, dark by nature and made to be moved. On a truck it stays inside the federal size limits, so it needs no oversize permit ([Federal Highway Administration](https://ops.fhwa.dot.gov/freight/publications/size_regs_final_rpt/)). The choice of container, and the work to make it light-tight, are in the [Container Report](container-report.md).

## The service wall

The wall that holds the pinhole also carries everything an operator needs to reach. Close to the wall the light cone is still narrow, so equipment can hang beside the pinhole without casting a shadow.

![The pinhole wall from inside: filters, power panel, chemistry shelf and pinhole.](pinhole-wall-elevation.png "full")

Keeping the pumps, switches, filters and chemistry on one wall also keeps cables and pipes short. The far wall is left empty for the film, and the floor between them for the tray.

The cone was checked in plan and in section against the position of every tank, pipe and cabinet. Nothing enters it. The analysis is in the [Equipment Layout](equipment-layout-report.md) report.

<!-- brochure:pagebreak -->

## The pinhole and front board

![The front board from inside the camera: the pinhole disc under its retaining ring, held by four star knobs.](proposal-view-pinhole.jpg)

The pinhole sits in a disc 80mm across, clamped against a soft neoprene washer by a ring and four hand knobs. Changing the disc takes about 30 seconds and no tools.

That makes the front of the camera interchangeable. A smaller hole gives finer detail and a longer exposure; a larger one gives a softer picture and a shorter exposure. A board drilled for a standard large-format shutter fits the same seat, so the container can also be used with a lens.

| Disc | Hole | Effect |
|---|---|---|
| Standard | <!-- BEGIN fact:pinhole_diameter_mm -->2.15<!-- END fact:pinhole_diameter_mm -->mm | Sharpest for this camera, f/<!-- BEGIN fact:f_number -->1041<!-- END fact:f_number --> |
| Fine | 1.5mm | More detail, about twice the exposure |
| Bright | 3.0mm | Softer, about half the exposure |
| Lens board | Copal or Compur 0, 1 or 3 | Takes a large-format lens |

![The front board: general arrangement.](pinhole-disc-holder-sheet1.png "full")

The board is fixed, because turning a pinhole changes nothing in the picture. Every metal part is cut flat from aluminum plate, with no lathe or milling work, so that any local shop can make it.

Full report: [Pinhole Disc Holder](pinhole-disc-holder-report.md).

<!-- brochure:pagebreak -->

## The film plane

![The film plane on its four depth rails. The muslin is held along all four edges by magnets, shown in red.](proposal-view-film.jpg)

This is the heart of the design. The film plane is one flat, rigid panel. Each corner rides on its own aluminum rail running from the pinhole wall to the back wall. Slide all four corners together and the picture gets smaller, brighter and wider in view. Slide the top pair forward and the plane tilts. Slide one side forward and it swings.

A rigid panel turning between four fixed rails has a problem to solve. As it turns, its corners swing inward, away from the rails. Each corner therefore has a pair of short cross-slides that take up the movement and a ball-joint rod end that takes up the angle. The panel turns without stretching, bending or twisting.

![One corner, seen from inside the camera. The orange and purple parts are the cross-slides; the panel's corner turns on a ball joint behind them.](proposal-view-corner.jpg)

| Film plane | Value |
|---|---|
| Picture | <!-- BEGIN fact:film_plane_width_mm -->4,134<!-- END fact:film_plane_width_mm --> × <!-- BEGIN fact:film_plane_height_mm -->1,933<!-- END fact:film_plane_height_mm -->mm |
| Tilt | up to <!-- BEGIN fact:film_plane_max_tilt -->40<!-- END fact:film_plane_max_tilt -->° either way |
| Swing | up to <!-- BEGIN fact:film_plane_max_swing -->28<!-- END fact:film_plane_max_swing -->° either way |
| Movement | By hand: slide each corner, then lock it with a knob |
| Magnets holding the muslin | <!-- BEGIN fact:magnet_count -->78<!-- END fact:magnet_count -->, every <!-- BEGIN fact:magnet_spacing_mm -->150<!-- END fact:magnet_spacing_mm -->mm |

![The film plane tilting (left) and swinging (right) within the container.](film-plane-e3.png "full")

There are no motors. The corners are moved by hand, set to a measured depth and clamped. A computer check moves the mechanism through its range and confirms that every corner stays on its rail and that nothing collides.

### Holding fourteen feet of cloth flat

The muslin has to stay taut for the whole exposure at any angle, and it is mounted under dim red light, largely by feel. Magnetic strips are bonded to the panel under each edge. <!-- BEGIN fact:magnet_count -->78<!-- END fact:magnet_count --> magnets, each with a knob to grip, press the cloth onto them: <!-- BEGIN fact:magnet_count_long -->28<!-- END fact:magnet_count_long --> along the top and bottom, <!-- BEGIN fact:magnet_count_side -->11<!-- END fact:magnet_count_side --> down each side. The top goes on first, from the center outward, then the sides, then the bottom. To take the exposed cloth down, the magnets are pulled off in the opposite order.

![The magnets around the muslin, numbered in the order they are placed.](film-plane-muslin-magnet-layout.png "full")

Full reports: [Film Plane Mechanism](film-plane-mechanism-report.md) and [Muslin Magnetic Mount](film-clamp-mechanism-report.md).

<!-- brochure:pagebreak -->

## The light-trap door

![The cargo-door end from outside. The drum turns inside a fixed housing; the whole panel is hinged.](proposal-view-light.jpg)

Someone has to be able to walk in and out while the film is exposed, or while wet sensitizer is drying, without letting in any daylight. The answer is the old darkroom revolving door, built to fit a container.

A fixed round housing has two openings, one facing outside and one facing in. Inside it turns a drum <!-- BEGIN fact:lt_drum_od_mm -->758<!-- END fact:lt_drum_od_mm -->mm across with a single opening. The operator steps in from outside, turns the drum around themselves, and steps out inside. The housing's solid walls always cover whichever opening the drum is not facing. At no position of the drum is there a straight path for light, and brush seals close the narrow gap around it.

| Light-trap door | Value |
|---|---|
| Standing height inside the drum | <!-- BEGIN fact:lt_drum_clear_height_mm -->1,873<!-- END fact:lt_drum_clear_height_mm -->mm |
| Opening to step through | about <!-- BEGIN fact:lt_passage_mm -->483<!-- END fact:lt_passage_mm -->mm |
| Panel | Steel frame with plastic skins, sealed around its edge |
| Swing for transport | about <!-- BEGIN fact:panel_swing_deg -->56<!-- END fact:panel_swing_deg -->°, inward |

![The light trap at each stage: entering, turning and leaving. Daylight has no path through at any point.](lighttrap-sheet7.png "full")

### One panel, three jobs

The drum is mounted in a panel that fills the end of the container. The panel hangs from a steel post on one side.

- **In use** it is latched shut against rubber seals.
- **For transport** it swings inward so that the drum clears the cargo doors, which then close and lock as on any other container.
- **In an emergency** two latches on the inside release it without tools. A person who cannot use the drum can always get out.

![The panel swung in for transport, seen from above.](hingepanel-sheet4.png "full")

Full report: [Hinged Light-Trap Panel](hinged-panel-report.md).

<!-- brochure:pagebreak -->

## Water

![The four tanks at the closed end: two of clean water above, used water and waste below.](proposal-view-tanks.jpg)

A cyanotype is developed in water, and a picture this size needs a lot of it: about <!-- BEGIN fact:blue_per_print_l -->114<!-- END fact:blue_per_print_l --> liters of clean water for each print. In a field or on a salt flat there is no tap and no drain, so the camera brings its water with it and takes the used water away.

The system has three circuits, each with its own color in every drawing.

| Circuit | Job | Tank |
|---|---|---|
| **Blue** | Clean water | Two upper tanks, <!-- BEGIN fact:blue_supply_l -->1,800<!-- END fact:blue_supply_l --> liters |
| **Brown** | Used wash water, filtered and used again | One lower tank |
| **Black** | Waste, held until a hauler collects it | One lower tank |

The first wash of each print uses filtered water from earlier prints. The later washes use clean water. Recycling raises the number of prints from about <!-- BEGIN fact:prints_no_recycle -->10<!-- END fact:prints_no_recycle --> to about <!-- BEGIN fact:prints_per_resupply -->15<!-- END fact:prints_per_resupply --> on one fill.

![The filter wall inside the camera. Three filters clean the wash water before it returns to its tank.](proposal-view-filters.jpg)

Each print returns most of its wash water to the lower tanks; the rest leaves with the wet cloth or evaporates. The recycled water passes a sample tap on its way back, where the operator checks its acidity. Water that fails the check, or is visibly colored, goes to the waste tank instead.

![Tank stack: section through the closed end of the container.](ibc-stacking-sheet1.png "full")

The clean water starts in the upper tanks and ends in the lower ones, so the camera becomes more stable as the day goes on. A steel frame holds all four tanks for the road.

<!-- brochure:pagebreak -->

### Washing a fourteen-foot print

![The tray, the walkway around it and the spray bar, which one person pushes across the print.](proposal-view-tray.jpg)

After the exposure the muslin comes off the film plane and is drawn face up across a shallow stainless-steel tray that fills the floor of the camera. A spray bar spans the tray on small wheels. One person, standing on the walkway, pushes it across the print with a pole.

The bar carries <!-- BEGIN fact:spray_bar_nozzle_count -->40<!-- END fact:spray_bar_nozzle_count --> small jets, <!-- BEGIN fact:spray_bar_nozzle_pitch_mm -->104<!-- END fact:spray_bar_nozzle_pitch_mm -->mm apart, pointing straight down. One pass takes about 44 seconds. The floor of the tray falls gently toward one side, where a gutter collects the water and a pump lifts it out while the washing goes on.

![Spray bar: section through the beam, wheels and jets.](spray-bar-sheet2.png "full")

Washing takes three passes over about 15 minutes. The first uses recycled water and carries away most of the sensitizer. The second and third use clean water.

The print turns from yellow-green to blue as the unexposed sensitizer washes away. This is the moment the picture appears.

Full reports: [Water Processing](water-system-report.md), [Processing Tray and Spray Bar](processing-tray-and-spray-bar.md) and [IBC Stacking](ibc-stacking-report.md).

<!-- brochure:pagebreak -->

## Power, light and air

![Power, lighting, ventilation and cooling, shown without the other systems.](proposal-view-air.jpg)

Everything inside the camera runs on 12-volt direct current. A 600-watt solar array charges a lithium iron phosphate battery that stores <!-- BEGIN fact:battery_usable_wh -->1,200<!-- END fact:battery_usable_wh --> watt-hours. In the reference climate, Palm Springs, the array makes about <!-- proposal:value electrical-report.md | energy:solar-wh-day --> watt-hours on an average day and about <!-- proposal:value electrical-report.md | energy:solar-wh-day-min --> in December. A day of three prints uses about <!-- proposal:value daily-consumption-report.md | energy:daily-wh-3 --> in a month that needs cooling. The camera makes more than it uses in every month, so the limit on a stay is water, not power.

Twelve volts is also the safety choice. In a steel box with water on the floor, household voltage would be dangerous; 12 volts is far below the level that can give a harmful shock, even to someone standing in water. The one exception is a small inverter that runs the cooler outside. It has its own ground-fault protection. Emergency stops inside and outside cut the battery.

![The service wall: solar controller, battery, switches and breakers on one panel, with the fold-down chemistry shelf beside it.](proposal-view-power.jpg)

![Power and lighting: where each cable, light, fan and pump sits.](electrical-sheet2.png "full")

### Light

Cyanotype is sensitive to ultraviolet and blue light, so the camera has two sets of lights. Red strips light the coating and loading. White strips are for cleaning, setting up and the later washes.

### Air

A closed steel container in desert sun can reach 65–75°C inside. Three measures bring it down to a working temperature of 25–32°C:

- a shade canopy over the whole container;
- an evaporative cooler outside, blowing through a light-tight duct;
- working early and late in the hottest months.

Two fans change the air 10 to 12 times an hour while anyone is inside. Their ducts turn corners between black baffles, so air passes and light does not. During the exposure the fans are off, to keep the film still.

![Air: from the intake at the door, along the container, to the exhaust at the closed end.](ventilation-sheet1.png "full")

Full reports: [Electrical](electrical-report.md), [Electrical Safety](electrical-safety-report.md) and [Ventilation and Cooling](ventilation-report.md).

<!-- brochure:pagebreak -->

## Walkway and structure

![The walkway, which runs around all four sides of the tray.](proposal-view-walk.jpg)

The tray fills the middle of the floor, so the working space is a raised walkway around its edge. It lets one person reach every side of the print, the tanks, the film plane and the door with dry feet and without stepping on the picture.

The deck is molded fiberglass grating with a gritty top, which does not rust or become slippery. It hangs on steel brackets bolted through the container's walls. None of it touches the tray, so chemistry cannot creep into the structure and the tray stays watertight. The deck is <!-- BEGIN fact:walkway_near_wide_w_mm -->500<!-- END fact:walkway_near_wide_w_mm -->mm deep in front of the power panel, where people stand to work, and 300mm elsewhere.

The deck over the spray bar has a narrow slot along its length for the pole. One section near the door lifts out so that the light-trap panel can swing in for transport.

![Walkway plan: the deck sections and the tray they surround.](walkway-sheet1.png "full")

### Weight

The camera is light for its size. A 20-foot container may weigh up to 30,480 kg; this one never reaches a fifth of that.

| State | Total weight |
|---|---|
| Empty, ready to travel | <!-- proposal:value weight-distribution-report.md | weight:wt-dry-total --> kg |
| With full water tanks | <!-- proposal:value weight-distribution-report.md | weight:wt-ready-total --> kg |
| After the last print, with used water aboard | <!-- proposal:value weight-distribution-report.md | weight:wt-exhausted-total --> kg |

Full reports: [Walkway](walkway-report.md) and [Weight Distribution](weight-distribution-report.md).

# Chemistry, Waste and Safety

## Two iron salts and water

The sensitizer is a mixture of ferric ammonium oxalate and potassium ferricyanide, in Mike Ware's formula. Light turns the iron from one form to another; that iron then combines with the ferricyanide to make Prussian blue, the pigment of the picture. Water washes out whatever the light did not reach.

There is no silver and no chemical developer. No compound in the process is classified as a carcinogen. Each print needs about <!-- BEGIN fact:sensitizer_l_per_print -->1.9<!-- END fact:sensitizer_l_per_print --> liters of sensitizer, rolled onto the cloth in two coats.

| Material | Where it is used | How it is handled |
|---|---|---|
| Ferric ammonium oxalate | Sensitizer, part A | Gloves and eye protection; no dust |
| Potassium ferricyanide | Sensitizer, part B | The same; kept away from strong acid |
| Citric acid | Correcting the recycled water | Dissolved first, then added |
| Vinegar | Cleaning the spray jets | Gloves; never with bleach |

A version of the formula with a little dichromate gives more contrast. It is left out of this design, because dichromate is a carcinogen and would make the wash water hazardous.

## Where the water goes

Nothing is poured on the ground. All wash water stays in closed tanks and leaves with a licensed liquid-waste hauler, or goes to a treatment plant that accepts it.

By its ingredients the water contains none of the metals on the federal and California hazardous-waste lists, and it is classified as non-hazardous. Composition alone cannot settle everything: the water does carry iron-bound cyanide and ammonium. An accredited laboratory will therefore test the first collected water before the first deployment, and the hauler will receive the results. If a test fails, the classification and the disposal route change.

The tanks are opaque for a reason. In the dark the iron-cyanide compound is very stable; strong light is what breaks it down.

## Keeping people safe

| Risk | How the design deals with it |
|---|---|
| Being shut in | The door panel opens from inside without tools |
| Heat | Shade, cooler and fans; no work above safe temperatures |
| Fumes | 10 to 12 air changes an hour while people work |
| Electric shock | 12-volt system; ground-fault protection on the one 120-volt circuit |
| Fire | A main fuse at the battery, a fuse on each circuit, two emergency stops |
| Slipping | A dry, gritted walkway above the wet tray |
| Chemistry | Gloves, glasses and apron; an eyewash within reach |

Before each phase of a print there is a checkpoint with a plain go or no-go decision: enough water, the right humidity, no light leaks, the shutter closed.

Full reports: [Chemistry and Toxicology](chemistry-toxicology-report.md) and [Wash-Water Classification](wash-water-classification.md).

# Building and Using It

## The order of building

The camera is assembled inside the container, so the order matters. The heavy, immovable things go in first. Then the space that is really left is measured, and only then are the precise parts cut to fit.

| Phase | Work | It ends when |
|---|---|---|
| 1. Set out | Tank frame, tanks and light-trap panel | The frame is square and the plumbing holds pressure |
| 2. Measure again | The real space is compared with the 3D model | The drawings match the container as bought |
| 3. Framing | Walkway brackets, tray, rails and plumbing | The deck carries its load and the tray holds water |
| 4. Electrical | Panel, battery, lights and wiring | Every circuit and emergency stop is tested |
| 5. Camera | Pinhole, film plane, drum and spray bar | The film moves through its full range in total darkness |

The views below look in through the back wall, toward the pinhole. In each one the parts added in that phase are in color, and everything already in place is gray.

![Phase 1: the tanks, their frame and the hinged panel.](proposal-build-1.jpg)

![Phase 3: tray, walkway, film rails, plumbing and filters.](proposal-build-3.jpg)

![Phase 4: power, lights, fans and cooler.](proposal-build-4.jpg)

![Phase 5: pinhole, film plane, drum and spray bar. The film panel is drawn see-through.](proposal-build-5.jpg)

Phase 2 is the safeguard in the plan. No two used containers are quite alike. Parts that depend on the interior are not ordered until the container has been measured, which protects the budget from expensive mistakes.

The build has been rehearsed in a 3D model that adds the parts step by step, to check that each one can still be brought in and reached. The sequence is in the [Construction Report](construction-report.md).

## Making one print

Making a picture with this camera is closer to setting up a stage than to pressing a shutter. The work falls into six steps.

| Step | What happens | Time |
|---|---|---|
| Set up | Level the container, open the doors, swing the panel out, raise the shade and solar array, check for light leaks | 1.5 hours |
| Load | Hang the muslin under red light, roll on two coats of sensitizer, let it dry to matte | 45 minutes |
| Compose | Set the tilt, swing and depth of the film and lock the corners | before coating |
| Expose | Open the pinhole and wait outside | 30–45 minutes |
| Develop | Draw the cloth across the tray and wash it three times | 20 minutes |
| Dry and close | Carry the print out and hang it, clean up, reset | 30 minutes |

**Finding the picture.** The container is placed by truck, so the first decision is made with a driver waiting. The long wall with the pinhole must face the subject, with nothing in the way. There is no viewfinder. The angle of view and the size of things on the cloth are worked out beforehand from the tables, and the tilt and swing from the renders.

**Coating.** The muslin goes up bare. The sensitizer is mixed and chilled in advance, filtered, and rolled on by hand under red light: one coat side to side, a second top to bottom while the first is still wet. The marks of the roller can show in the finished print, as brush marks do in smaller hand-coated cyanotypes.

**Waiting.** When the pinhole opens, the fans stop and the camera is left alone. The operators watch the light. If cloud comes over, the exposure is lengthened.

**Washing.** Inside, under red light again, the cloth comes down and goes into the tray. The bar passes over it, the water runs off, and the white lights come on while the blue deepens.

**Drying.** The light-trap panel swings open, and the print is carried out and hung in the open air. It dries within the hour, and its color goes on darkening as it does.

The first print of a trip takes five to five and a half hours, including two hours of preparation before travel. After that, three prints make a realistic day.

The preparation is slow, the exposure is slower, and most of it is done by hand in near darkness. That pace is part of the work, and it is what visitors are invited into.

Every step is written down as a checklist, one action to a line, in the [Operating Manual](operating-manual.md).

## Moving it

The camera travels as an ordinary container on a hired tilt-bed truck. The trucking company supplies the driver.

Packing up reverses the set-up. The film plane is locked, the loose walkway section and two short rails come out, the light-trap panel swings in and is braced to the wall, and the cargo doors close over it. From outside there is little to show that it is a camera.

A move of up to 100 miles is an everyday job for a container hauler, so the camera can go to a school, a festival or an empty valley. Moving costs are in the budget that follows.

# Budget and Support

## How the budget was made

Every part of the camera is in one register with its size, supplier and price. The budget is added up from that register by a program, so a change in the design changes the budget at the same time. Three totals are kept: low, standard and high. The figures below are the standard ones.

<!-- proposal:section funding-proposal.md | 6. Budget and Use of Funds -->

## What each print costs

Once the camera exists, a print costs about <!-- proposal:value funding-proposal.md | costing:fund-perprint --> in chemistry, cloth and water, and an edition of 50 costs about <!-- proposal:value funding-proposal.md | costing:fund-50run -->. The range is <!-- proposal:value funding-proposal.md | costing:fund-perprint-range -->, depending on the strength of sensitizer the trials settle on.

The largest cost is the instrument itself, which stays useful long after the funded year.

# Engineering Drawings

The design is recorded in more than 150 drawing sheets, enough for a shop to make each part. The ten that follow show how the main systems fit together. All are on the site, in [All Diagrams](all-diagrams.md).

| Drawing | What it shows |
|---|---|
| Floor plan | Every system in place, and the light cone they stay clear of |
| Film plane, plan | The four rails and the range of swing |
| Film plane, lower corner | The most intricate mechanism in the camera, piece by piece |
| Film plane, hanging | How the panel is carried at top and bottom |
| Light-trap door, front | The panel that closes the end of the container |
| Light trap, section | The drum, its housing and its bearings |
| Water system | Every tank, pump, valve and filter |
| Washing tray | The three-piece stainless-steel tray and its slope |
| Power system | From solar array to the six circuits |
| Walkway bracket | How the deck is carried by the container's walls |

![Floor plan. The light cone runs from the pinhole wall to the film; everything else stands outside it.](container-floorplan.png "full")

![Film plane: plan view of the four rails and the range of swing.](film-plane-e1.png "full")

![Film plane: one lower corner in detail, with its sections and assembly notes.](film-plane-e5.png "full")

![Film plane: how the panel hangs on its upper and lower corners.](film-plane-e6.png "full")

![Light-trap door: front elevation, from outside.](hingepanel-sheet1.png "full")

![Light trap: vertical section through the drum and housing.](lighttrap-sheet1.png "full")

![Water system: every tank, pump, valve and filter, in its circuit color.](water-system-sheet1.png "full")

![Washing tray: the three stainless-steel panels, their slope and the gutter.](spray-bar-sheet11.png "full")

![Power system: from the solar array to the six circuits.](electrical-sheet1.png "full")

![Walkway: section through one wall bracket.](walkway-sheet2.png "full")

# Sources and License

## Principal sources

- Rayleigh, Lord (1891). [On Pin-hole Photography](https://www.tandfonline.com/loi/tphm18). *Philosophical Magazine*, Series 5, vol. 31.
- Young, M. (1971). [Pinhole Optics](https://doi.org/10.1364/AO.10.002763). *Applied Optics*, vol. 10.
- Young, M. (1972). [Pinhole Imagery](https://doi.org/10.1119/1.1986624). *American Journal of Physics*, vol. 40.
- Ware, M. [The New Cyanotype Process](https://www.mikeware.co.uk/mikeware/New_Cyanotype_Process.html).
- Ware, M. [Cyanomicon](https://www.mikeware.co.uk/downloads/Cyanomicon.pdf).
- Federal Highway Administration. [Federal Size Regulations for Commercial Motor Vehicles](https://ops.fhwa.dot.gov/freight/publications/size_regs_final_rpt/).
- U.S. EPA. [40 CFR 261.24, Toxicity Characteristic](https://www.law.cornell.edu/cfr/text/40/261.24).
- State of California. [22 CCR 66261.24, Characteristic of Toxicity](https://www.law.cornell.edu/regulations/california/22-CCR-66261.24).
- American Boat and Yacht Council. [E-11, AC and DC Electrical Systems on Boats](https://abycinc.org/), the nearest standard for low-voltage power in a wet metal enclosure.
- [The Great Picture](https://en.wikipedia.org/wiki/The_Great_Picture), [Liminal Camera](https://massmoca.org/event/liminal-camera/) and [Cameratruck](https://coolhunting.com/tech/cameratruck/): earlier room-sized cameras.

Each technical report on the site lists the sources for its own figures.

## The full documentation

This document is a summary. The complete set, with every report, drawing, parts list, 3D model and calculation, is free to read at [thebigshoebox.org](https://thebigshoebox.org/).

## About the pictures

The 3D views are drawn from the project's own design model. The landscape shown on the film is an invented scene, used to show how the camera would record a subject. No photograph in this document was made by the camera, because it has not been built.

## License

The project is © 2026 Alvin Richards and is published under the GNU Affero General Public License, version 3. The design may be copied, built and changed by anyone, provided that changes are shared under the same terms.
