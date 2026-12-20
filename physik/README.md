# BeamNG test build L67: build and tests

The scripts build the `eld76_cadillac` mod from `../modell/` and test it in the BeamNG 0.41 console client on the workstation (`console.x64`, 2 kHz, without graphics). All values below come from these runs. Graphics, lighting and the steering wheel on screen cannot be checked this way.

## Commands

The Cadillac is installed in the normal BeamNG profile and in a separate game profile. For the standard profile start BeamNG via Steam. For the game profile, quit BeamNG first and choose **BeamNG – Cadillac** in the KDE application menu. `spiel` installs the entry `~/.local/share/applications/eld76-cadillac.desktop` with `-userpath /home/alex/eld76_build_upBEuy/spielprofil`.

| Command | Purpose |
|---|---|
| `bash run --assets` | build JBeam and test DAE, run `probe.lua`, abort on errors |
| `QUICK=1 bash run` | spawn only, static sag and permanent deformation (`quick.lua`) |
| `FLEX=1 bash run` | elastic deformation of the body under load (`flex.lua`) |
| `TURN=stock bash run` / `TURN=1 bash run` | cornering with the three comparison cars and the L67, or only the L67 |
| `FOLD=1 bash run --assets` | convertible top path in the simulation against the planned path, switch states, driver position, doors |
| `ROUGH=stock bash run` / `ROUGH=1 bash run` | drop from 0.5, 1.0 and 1.6 m, road wave 80 mm at 50 and 100 km/h; Moonhawk, Bluebuck, Fullsize and L67, or only L67 (`rough.lua`) |
| `RAMP=1 bash run` | articulation at slow speed with the left front wheel on a 160 mm high ramp (`ramp.lua`) |
| `LOCK=1 bash run` | launch at full throttle and full lock to both sides, on level ground and on 15 and 25 % grades: steering angle, camber, tie rod length (`lockstart.lua`) |
| `HILL=1 bash run` | right wheels roll over a 250 mm high hill at 15, 30 and 50 km/h: camber, toe, wheel travel, bump-stop forces, fractures (`hill.lua`) |
| `ACCEL=stock bash run` / `ACCEL=1 bash run` | full throttle from standstill in D: 30 to 100 mph, 0-100 km/h, quarter mile, shift points (`accel.lua`) |
| `SLIDE=stock bash run` / `SLIDE=1 bash run` | handbrake at 60 km/h straight ahead and with 25 % steering: judder of the rear wheels relative to the body (`slide.lua`) |
| `bash ansicht <ansichten.json>` | Workbench images of the test DAE in Blender on the workstation to `vorschau/`, plus ray and collision checks (`ansicht.py`) |
| `bash ansicht passung.json` | convertible top and fenders from both sides, view under the dashboard with the door open, and collision check during folding |
| `bash ansicht cockpit.json` | speedometer at 40 mph with steering wheel at 0 and 180 degrees, steering column and interior colours 072 and 242 |
| `bash ansicht r13-views.json` | speedometer needle at 0, 30, 55 and 85 mph, steering column in the sleeve, parade boot from three sides, parcel shelf behind the rear seat back |
| `uv run --with numpy --with scipy --with pillow python cockpit.py` | runout, view of the dial from the driver's eye, distance of the license plates to the bracket, position of speedometer, needle, steering column and parade boot (round 13) |
| `TRIM=1 bash run` | load all eleven factory trims with the Utah license plate at the rear and no front plate |
| `bash spiel` / `bash spiel --copy` | copy mod into the game profile, start the game or copy only |
| `bash spiel --both` | copy only the Cadillac into both game profiles and compare the files by checksum |
| `uv run --with numpy --with scipy python -I statics.py --modes` | torsion and bending of the free mesh, mode shapes |
| `uv run --with numpy --with scipy python -I compare.py` | comparison with the stock Fullsize, data from `stockdump.lua` |
| `uv run --with numpy python -I coverage.py` | distance of the flexbody points to their nodes |

`stockdump.lua` runs like `probe.lua` in the console client and writes `dump_fullsize.json` and `dump_eld76_cadillac.json` to the test profile. `compare.py` reads the copies in `vergleich_stock/`.

## What `run` treats as a failure

- instability, Lua error, missing `L67 FINISHED`
- broken beams or permanent deformation over 0.5 mm after idling, doors, convertible top, driving up to 110 km/h, full braking, three slalom-braking cycles and a jump
- triggered damage groups (glass, lamps) without a collision
- rear brake disc warmer than 45 °C after 60 s standstill (cause of the smoking in round 2)
- missing lamps, wrong light cones, low or high beam not switchable, missing indicator pulses or the opposite side flashing too
- fracture in the parking bump, damaged headlights or glass in the city crash (29 km/h) or wrong damage side in the offset impact. Since round 9 the indicator in the bumper may break in the city crash.
- detached hood falls through the car (self-collision)
- in `flex.lua` a broken beam
- in `loose.lua` after 4.5 s a point more than 100 mm below its starting height, or without an impulse a mean drop outside 5 to 55 mm
- in `foldcheck.py` a fracture or triggered damage during folding, more than 20 mm deviation of a top node from the planned path, more than 3 mm closing error or a wrong switch state
- in `rough.lua` a fracture of the passenger cell in one of the five tests. In the three drop heights and at 50 km/h over the wave no beam may break otherwise either and no damage group may trigger.
- in `ramp.lua` a fracture, a plateau not reached or a front suspension share of the articulation outside 35 to 50 %.

## Body stiffness

BeamNG's explicit solver limits the spring rate at each node through its mass. For each node, `build.py` computes the largest eigenvalue of (k·dt² + 2·dt·c)/m over all beams and scales beams that are too stiff down. Frame and body may go up to 2.4, all other parts up to 1.8. The stock Fullsize sits at a median of 2.5 on the frame (p90 3.1) and 1.95 on the body (p90 2.5). Most frame and body nodes sit at this limit. More stiffness would only be possible with heavier or fewer nodes.

`bracing.py` adds substitute beams for the stiffness of the box sections, cowl, rear bulkhead and floor structure. Two diagonals span across the open interior at beltline height from the cowl to the rear bulkhead. They stand in for the stiffness that rocker panels and floor provide in the real convertible, and have no counterpart on the vehicle. They carry 14 % of the torsional energy.

`compare.py` loads both vehicles the same way: torsion with ±1000 Nm at the frame nodes near the axles, bending with 2000 N at the centre of the wheelbase. Linear, without preload, without contact. The numbers are useful for comparison, not factory figures. The stock Fullsize is a sedan with a roof.

| As of 19 Dec | Torsion | Bending | Natural frequencies frame and body |
|---|---|---|---|
| Stock Fullsize | 16,900 Nm/° | 0.53 mm | from 46 Hz |
| L67 | 7,160 Nm/° | 0.81 mm | from 21 Hz |

`flex.lua` measures against a reference frame at the centre of the car. Full braking from 68 km/h, maximum deflection in mm:

| Point | Round 3 | Round 4 |
|---|---|---|
| front frame end `r0L1` | 71 | 9.5 |
| front bumper | 91 | 11 |
| window frame top | 58 | 4.7 |
| hood centre | 51 | 7.9 |
| front fender | 62 | 8.6 |
| steering wheel mount | 25 | 2.1 |

One to two seconds after a jump the front bumper still moves 0.9 mm (round 3: 12 mm).

## Earlier crashes into a rigid wall (`probe.lua`, before round 5)

| Case | Impact | Front frame L/R | triggered | Left door aperture |
|---|---|---|---|---|
| frontal | 24 km/h | 0 / 0 mm | none, grille pushed in 112 mm | -1 mm |
| frontal | 49 km/h | 386 / 262 mm | headlights, indicators, windshield, bumper detached | -2 mm |
| offset left | 64 km/h | 434 / 0 mm | left headlight and indicator, windshield, bumper detached | -34 mm |
| frontal | 76 km/h | 478 / 449 mm | headlights, indicators, windshield, bumper detached | -7 mm |

Hood, grille, fenders and doors stay attached to the car in all four cases.

## Round 5: Front suspension, plasticity, small parts, glass

`WHEEL=1 bash run` (`wheel.lua`) applies full throttle at full steering lock, at 0.6 steering from standstill and from 30 km/h, and at 0.3 from 60 km/h. Previously the spinning inner wheel oscillated at about 10 Hz through ±16° about the steering axis; the axle end moved by up to 137 mm. Causes: steering knuckle, control arms and tie rod were three to five times softer for their mass than on the stock Fullsize, and the estimated steering axis was vertical with a 141 mm scrub radius. Now the stock ratios apply (tie rod 12 MN/m, control arms 14 MN/m with damping below 500 Hz, wheel hub 8.5 MN/m), an estimated kingpin inclination of about 10° with 2.3° caster and 66 mm scrub radius, and a steering damper. In steady state the axle end moves at most 2 mm. `hardpoints.json` is unchanged; the shift of the ball joints is in `build.py`.

Yield limits and damping of body and add-on parts follow the stock Fullsize (`build.py`, tables `YIELD` and `DAMP`). Spring-back at the end of the crashes, as a share of maximum indentation:

| Case | Hood before / now | Frame end before / now |
|---|---|---|
| 49 km/h frontal | 101 % / 82 % | 23 % / 2 % |
| 64 km/h offset | 24 % / 13 % | 11 % / 6 % |
| 76 km/h frontal | 99 % / 46 % | 1 % / 1 % |

At 24 km/h hood and frame remain elastic; the grille retains 97 mm.

`hierarchy.py` determines for each flexbody which assembly its points are attached to. Indicators, parking lights, license plate frames, seats, wheel arch liners, floor pan, tank, spare wheel, steering column, gear lever and instruments now each follow exactly one assembly. To achieve this, `parking_optics` and `plate_surround` are split in the test DAE. Only dampers, springs, links, tie rods and driveshafts still span two assemblies.

The side windows travel along a path with a 21° rotation into the cavity of the door and quarter panel (`window_path` in `panels.py`). When retracted they lie at x 0.88 to 0.94 m, z 0.52 to 0.86 m.

Glass following the stock textures `fullsize_glass_*`: colour sRGB 0.525/0.588/0.580, opacity 0.29, metallic 1, roughness near 0, premultiplied transparency, no shadow casting. Cracked glass has a normal map generated from the crack pattern.

## Round 6: Road load, lids, glass, damping

`TOP=1 bash run` (`topspeed.lua`) runs 80 s at full throttle and then coasts for 30 s at idle. Rolling and aerodynamic drag follow from the coast-down. Before: 163 km/h, CdA 2.11 m². The tyres had no `dragCoef`; BeamNG then treats every tyre triangle like a flat plate. With the stock value 5, CdA was 1.02 m² and top speed 196 km/h. Documented is 109 to 115 mph. `AERO=1.35` raises the body's share: CdA 1.43 m², 183 km/h after 80 s, 0–100 km/h in about 10.5 s. Tyre pressure 32 psi instead of 28.

`LOOSE=1 bash run` (`loose.lua`) releases the hood or deck lid from all fasteners, optionally with an upward impulse. Before, the hood sank a mean 190 mm into the engine bay and the deck lid 230 mm into the boot. `contacts.py` places collision strips 50 mm below the edges as bearing flanges: fenders, radiator support, cowl, drip rails and rear closure. Now both sink by 30 to 35 mm. If the deck lid is thrown up, it slides backwards and its rear wall hangs up to 210 mm lower.

Glass double-shelled like on the stock Fullsize: `assets.py` splits each window into an outer surface (`eld76_glass`) and an inner surface (`eld76_glass_int`, black environment map instead of sky reflection).

Damping with a cutoff frequency (`dampCutoffHz`) as on the stock control arms: struts below 60 Hz, bracing beams as well as hood, deck lid, fenders and bumpers below 150 Hz. The stability calculation counts the damping of such beams only at f/1000. Residual oscillation one to two seconds after a jump (`flex.lua`, mm):

| Point | Round 5 | Round 6 |
|---|---|---|
| window frame top | 0.44 | 0.19 |
| hood | 0.49 | 0.26 |
| deck lid | 0.69 | 0.34 |
| rear bumper | 0.50 | 0.31 |
| front bumper | 0.60 | 0.41 |

## Round 7: Bluebuck, Barstow and Moonhawk (20 Dec 2026)

Compared were the `*_suspension_F.jbeam`, `*_suspension_R.jbeam`, `*_bumper_F.jbeam` and light definitions installed with BeamNG 0.41. The characteristic curves and fracture limits of the L67 are modelling assumptions. Reference runs: `r7-base.log`, `r7-flex0.log`. Results: `r7-d.log`, `r7-flex2.log`, `r7-WHEEL.log`, `r7-LOOSE.log`, `r7-TOP.log`.

### Dampers

On all three comparison cars the damping in the fast rebound stage drops by half. The transition is at 0.15 m/s piston speed at the front and at 0.25 m/s (Moonhawk) and 0.30 m/s (Bluebuck, Barstow) at the rear. The L67 uses 0.15 and 0.30 m/s and halves compression and rebound beyond the threshold. Spring rates and low-speed damping remain as in round 6.

`FLEX=1 bash run`: vertical acceleration from the vehicle's velocity change over about 10 ms, excluding the first 120 ms of the artificial impulse. The peak at landing drops from 1.285 to 1.169 g, in the following interval from 0.076 to 0.039 g. In return, maximum travel at the left front axle end rises from 52 to 56 mm, at the rear from 76 to 81 mm. The hood moves 2.8 instead of 4.4 mm on landing, and 0.35 instead of 0.26 mm in the second residual-oscillation interval. `WHEEL`: at most 8 mm at the front axle end in steady state. `TOP`: 182.8 km/h after 80 s. `LOOSE`: without an impulse the hood sinks 32 mm, the deck lid 35 mm.

### Bumper and load paths

The upper support and the frame brackets had one shared fracture group per side. Now they can tear out separately. As on Bluebuck and Moonhawk, pure compression struts to the second frame cross-section are added. The check for detached parts does not count these struts as tension connections. In addition, the damping for `bumper` now also covers `bumperF`. The old naming rule only matched `bumperR`.

With a fracture load of 31 kN at the frame brackets the bumper tore off completely in the offset crash. The right indicator also failed (`r7-c.log`). At 57 kN the brackets held even in the heavy frontal test. With the previous 41 kN and separate fracture groups, the right brackets release in the offset impact while the bumper is still attached on the left. At 76 km/h frontal it remains attached on both sides. Whether it sits too firmly in this case is open without a real-world comparison.

| Test | Highest measured impact speed | Frame shortening L/R | Damage to lights and glass |
|---|---:|---:|---|
| Parking bump | 7.8 km/h | 0 / 0 mm | none, no beam broken |
| City | 29.0 km/h | 3 / 3 mm | none |
| Frontal | 53.4 km/h | 187 / 188 mm | headlights and indicators on both sides |
| Offset left | 64.2 km/h | 479 / -13 mm | left headlight and indicator, windshield |
| Heavy frontal | 75.7 km/h | 400 / 346 mm | headlights and indicators on both sides, windshield |

Speed is sampled every 50 ms. The left floor section `c0F2L` to `c5F2L` shortens by 104 instead of 117 mm in the offset impact. In the heavy frontal test it shortens by 43 instead of 64 mm, and the cowl widens by 32 instead of 18 mm.

### Headlights and indicators

The game log of 19 Dec contains only `lights=0`. The cache held the previous material names. The cause of the visible fault is therefore not unambiguously established. With a grid of 36 × 21 rays onto the left indicator lens, 144 hit the brass ribs in front of it first. Now lens and ribs glow together. The indicators are attached to the bumper nodes. The parking light uses 8 % of maximum emission; the indicator pulse adds 92 %.

As on the Moonhawk, smoothed filament signals drive the US sealed-beam units from `common` and the reflector and lens materials. `--assets` checks all 23 material assignments in the DAE against the `glowMap`. `probe.lua` operates the light switches through the vehicle electrics. Low and high beam each reach 0.9999, the indicators 0.006 to 0.994, the opposite side stays at 0. The hazard warning drives both sides. In the graphics client `eld76Light` additionally logs the registered material switches and the active headlight surfaces. Expected: `frontSwitches=16`, `headOn=0/6/12` for off, low and high beam. Visual check: `N`, comma, period, slash (default mapping).

## Round 8: Steering, interior and convertible top (20 Dec 2026)

`turn.lua` drives each car's default configuration on asphalt. At idle, a longitudinal acceleration maintains the speed. Steering input is identical for all vehicles (`FILTER_DIRECT`). Path and yaw angle between 1.5 and 3.5 s give the diameter of the driven circle. This is not a turning circle measured to the outer tyre edge. `yaw400` measures the yaw angle 0.4 s after steering input. Reference: `r8-ref.log`.

The tie rods now respond directly to `steering_input`. The hydros run at 2.1 instead of 0.65 and 570° steering wheel angle per side. The LR78 have cross ribs between rim and tread as well as belt and circumferential reinforcements. Springs and damper curves come from round 7.

| Target speed and input | Bluebuck | Barstow | Moonhawk | L67 before | L67 now |
|---|---:|---:|---:|---:|---:|
| 10 km/h, 100 % | 9.73 m | 8.24 m | 8.24 m | 13.02 m | 10.40 m |
| 35 km/h, 25 % | 52.68 m | 43.41 m | 43.84 m | 98.73 m | 52.34 m |
| 65 km/h, 10 % | 216.39 m | 145.95 m | 155.76 m | 521.47 m | 168.88 m |
| 95 km/h, 5 % | 643.14 m | 443.53 m | 466.22 m | 1,355.00 m | 440.34 m |

At 35 km/h the car turns through 4.96° instead of 1.02° in the first 0.4 s. At 95 km/h its circle is just below Barstow's. At full lock it needs 67 cm more than the Bluebuck. The landing peak rises from 1.169 to 1.237 g, the first residual oscillation from 0.039 to 0.046 g. After 80 s at full throttle the L67 reaches 183.4 km/h.

### Doors, seats and tyres

`meshwork.py` edits the game copy. Two 1.22 m strips from `interior` per side now follow their respective door. Between trim and outer skin sits a closed body with seal and lock plate. From behind, at 430 to 900 mm height and 860 to 975 mm from the centre, 886 of 1104 rays per door passed through the rear door closure. Now every ray hits the door within 160 mm. The seat cushions have closed cores. The two fittings on each front seat back stay chrome-plated. The whitewall sits on the continuous outer tyre sidewall, inner radius 225.5 mm, outer radius 262.5 mm.

### Windows and driver camera

The six windows have separate inner and outer surfaces. Their own textures follow the unprinted area of the Moonhawk glass (sRGB 124/152/154, opacity 110/255, roughness 4/255, metallic factor 0.9). Outside the environment is reflected; inside `BlackSkyCubemap` is used. The cracked state has its own colour and normal map.

The driver's viewpoint is on the left at (403, 106, 1215) mm in the vehicle coordinate system. Six braces hold the camera node. The console client normally skips camera processing, so `foldtest.lua` calls this step explicitly. From the eye, `foldcheck.py` checks the clear view through both windshield surfaces at -5°, 0° and +5°.

### Convertible top

Four separate frames carry fabric and binding. The last frame takes the complete rear window and the side fabric panels with it. In the first attempt a cut ran through the side panel. The halves gaped apart when folding. The new cuts at y = -47, 300 and 644 mm have fabric allowances up to the respective pivot axis. The front frame caught on the windshield frame when closing. The fabric triangles therefore carry only air load, while the bows continue to take contact forces.

At 82.3 % of the smoothed stroke the rear section disappears below the rear edge. The rigid continuation of the side panel would later run into the wheel arch. Only at the lower stop does the controller hide the remaining fabric and show the cover with welt. The motion in the well is an approximation. The console check captures the switch commands through a substitute object and reconstructs the position of the DAE from the measured nodes. It does not check rendered pixels.

At 25 measurement stations the pivot axes of the two halves stayed at most 0.55 mm apart. After closing, the largest deviation from the start was 0.02 mm. The highest point of the stowed roof lay 79 mm below the lowest edge of the cover. When the side panel is hidden, 29.5 mm remained to the unloaded tyre in the calculation. The static clearance check still flags the large node spacings on seat backs and roof. The frames themselves deviate by at most 0.51 mm from their rigid shape during the motion.

Stationary: `Alt+V` for the convertible top, `Alt+F` and `Alt+B` for the doors. For the visual check, also open the roof from the driver's perspective and inspect the back of the doors from outside.

### Verification runs

`r8-final.log`, `r8-final-{FOLD,TURN,FLEX,WHEEL,TOP,LOOSE}.log`: no fractures or permanent deformation in the driving programme. In the city impact, the short rear tab of the bumper triggered the indicator damage at first. Triggering now requires at least 3.5 mm permanent deformation and 3.5 % of the beam length at the indicator bracket. Parking bump and city remain free of light or glass damage; frontal knocks out both sides, offset only the left. The windshield cracks in the offset and heavy frontal impacts.

The loose deck lid slipped past the rear support after the impulse. With the additional support at the lock and front edge, the lowest point drops by 68 instead of 256 mm. Without an impulse, hood and deck lid each sit a mean 32 mm lower.

## Round 9: Convertible top path, edges, glass, rear axle and body (20 Dec 2026)

### Convertible top

The well behind the rear seat back is only 0.48 m long (wall behind the seat back at y = 1.30 to 1.36 m, tack strip at 1.785 m). The rigid rear section from round 8 is 1.14 m long. It therefore slid backwards through the cover and boot lid and was then hidden. Now it is a mesh of 23 nodes on fabric and rear window that follows `folding.deform()`. Between 42 and 97 % of the stroke the outer 180 mm of the side panels pull in by 65 mm. The fabric lifts 50 mm off the beltline, gathers backwards against the tack strip and then lowers into the well. The front three frames fold as before in the first half of the stroke and then rest on the rear bow. Actuators also connect the frames across the cut edges so the parts stay flush when closed. Only at the stop does the parade boot replace the package. It is 60 % higher than before and covers the package up to 1.08 m.

`ansicht.py` checks the path with BVH intersections in Blender against all flexbodies the game renders. Between 50 and 99 % of the stroke no convertible top part intersects the body or interior. When closed, only the pads at the window frame and on the tack strip touch. In the simulation no top node deviates more than 9.9 mm from the planned path. The additional damping of the actuators lets them lag somewhat. The closing error is 0.01 mm, the step between parts when closed at most 0.11 mm (`seams.py`). Folding triggers no damage.

### Edges and holes

The marks in the game images trace back to the following causes:

| Location | Cause | Change |
|---|---|---|
| Rear corner above the deck | `roof_well_seal`, a fabric band 21 mm outwards and 69 mm downwards | removed |
| Beltline behind the door | padded roll of the side trim reached below the side window | outer 70 mm lowered by 28 mm |
| Top edge of the door | lid of the door filler body from round 8 visible through the window slot | filler body only in the rear 68 mm, lid below the slot, dark |
| Under the dashboard with the door open | hinge pillar missing, view into the wheel arch and engine bay; the brake booster carried the whitewall material and protruded 25 mm through the firewall | painted pillar body ahead of the door's swing arc; booster behind the firewall, metal material |
| Reflections in the windows | corner normals of the 4 mm thick windows averaged with the edge | each shell smoothed separately up to 25° |

### Glass

The outer surface has 29 instead of 43 % opacity and a lighter base colour, the inner surface only 9 %. From the driver's seat, the view forwards and to the side hits only the inner surfaces. In round 8 they darkened the view by 43 %, more at the edges because of the bent normals.

### Rear axle and body

Correction from round 12: up to and including round 11 the wave test rig stood 300 mm too high. All earlier wave runs involved an obstacle 300 to 380 mm above the road. The drop tests are independent of this.

`rough.lua` drops each car from 0.5, 1.0 and 1.6 m and drives it over the obstacle with 15° ramps. Measured are permanently deformed beams (more than 1 mm and 0.5 %), fractures, triggered damage, the twist of the body shell between cowl and rear axle, and motions that persist 1 to 3 s after the impact. Reference run of the stock cars: `r9-rough5.log`.

| Case | Fullsize | L67 round 8 | L67 round 9 |
|---|---|---|---|
| Drop from 1.0 m | 5 beams permanently deformed, at most 9.0 mm | none | none, at most 4.2 mm |
| Drop from 1.6 m | 15 beams, 11.8 mm, windshield broken | 2 beams, 6.8 mm | 24 beams, 8.4 mm |
| Wave at 50 km/h | 49 beams, engine mounts torn | 17 beams, windshield cracked | 12 beams, windshield intact |
| Wave at 100 km/h | front and frame parts torn, both windows broken | rear axle and subframe torn, car rolls over | front control arms and rear links torn, windshield cracked, no rollover |
| Twist at 50 km/h, peak and decay | 0.34°, 1.4 s | not measured comparably | 1.16°, 1.7 s |

After landing from 1 m the cowl oscillates against the cabin floor at about 11 Hz. Between 0.1 and 1.1 s after touchdown the amplitude fell to 10.7 mm with this round's first setting (damping 8× below 60 Hz) and to 1.8 mm with the current one. The boot lid moves longest afterwards, at 13 mm. The wheels settle more calmly after drop and wave than on all three stock cars. In the `probe.lua` driving programme nothing remains permanently deformed. `FLEX`, `WHEEL`, `TOP` (183.2 km/h), `TURN` and `LOOSE` match the round 8 values.

The stock rear axle of the Fullsize yields at 38 to 121 kN and breaks at 245 to 541 kN. On the L67, links, axle housing, lateral locating link and knuckles broke at 81 to 103 kN. Now they break only at 300 to 500 kN, with nearly the same yield limits. Damper eyes and limiting straps hold 250 to 325 kN. The bushings of the front control arms break at 700 instead of 227.5 kN, the knuckles at 700 instead of 208 kN. At 100 km/h over the wave both front wheels otherwise tore off and the car rolled over.

The yield limits of the shell are now at or below those of the Fullsize: frame 0.25, body 0.30, doors 0.40, fenders 0.45, deck lid 0.55, front 0.60 and hood 0.70 of the round 8 values. Excluded are nodes where actuators, springs or dampers attach. Otherwise a floor beam at the convertible top anchor `c9F0` tore during folding. Shell beams break only at eight times their yield load, never on the Fullsize. The damping of frame and shell is 32×, on doors and front 8×. It acts only below 30 Hz and thus barely loads the 1 kHz stability mode. Glass surfaces, deck lid, hood and convertible top have 6× the damping of their mounts below 60 Hz.

## Round 10: Glass, chrome, acceleration and rear axle (20 Dec 2026)

### Glass and chrome

In rounds 8 and 9 the running game never loaded the changed glass materials. In the log the textures for tyres, broken glass and emblem were imported, the glass textures were not. BeamNG keeps a material with a given name for the whole session. Ctrl+R reloads shape and JBeam, but not materials. What was visible was therefore the dark, metallic glass from round 7. Glass and chrome are now called `eld76_r10glass`, `eld76_r10glass_int` and `eld76_r10chrome`. `build.py` sets the new names in the JBeam as well, `assets.py` in the DAE and material file.

The glass textures are dropped. Like `bluebuck_glass`, the outer surface is non-metallic, with 24 % opacity and a greenish tint (linear 0.22/0.30/0.30, stock 0.20/0.31/0.32 at 43 %). The inner surface, like `*_glass_int`, is metallic with a black sky and darkens the view from the seat by 8 %. Chrome follows `generic_chrome` (base colour 0.95/0.95/0.98, metallic 1, roughness 0.05).

### Acceleration

The torque curve sat at 530 Nm and 215 hp, level with the fuel-injected version. It is now scaled to the net rating of the L67 carburettor engine: 488 Nm at 2,000 rpm and 190 hp at 3,600 rpm, with the shape unchanged. So that top speed does not fall below the period figures, the body drag drops from 1.35 to 1.15 times the base value (about CdA 1.16 m²). Upshifts occur at 3,800 instead of 3,950 rpm.

| | L67 round 9 | L67 now | Period figures |
|---|---:|---:|---|
| 0-60 mph | 10.0 s | 11.2 s | 10.9 s (Motor Trend 7/1975, coupé, 190 hp), 12.9 s (1975 coupé), 11.4 s (1976 with 215 hp) |
| 0-100 km/h | 10.7 s | 12.0 s | |
| 0-100 mph | 33.9 s | 38.8 s | 37.8 s (215 hp) to 42.9 s (1975 coupé) |
| Quarter mile | 17.6 s, 80 mph | 18.3 s, 77 mph | 18.4 s, 78 mph (215 hp), 19.5 s, 75 mph (1975 coupé) |
| Top speed after 80 s | 183.2 km/h | 181.0 km/h | 109 to 115 mph |

Sources and classification in `../docs/02-driving-characteristics-and-simulation.md`. The NotoriousLuxury figures name no test source. Only the Motor Trend test with 10.9 s is documented. `info_L67.json` now lists power, torque and the measured performance figures.

### Rear axle when sliding with the handbrake

`slide.lua` accelerates the car to 60 km/h, applies the handbrake and measures for 2.2 s the motion of the rear wheel centres relative to the body, after subtracting a 0.2 s moving average, as well as the judder of wheel speed. RMS values, stock cars: Moonhawk, Bluebuck, Fullsize (`r10-s5.log`).

| | Stock | L67 round 9 | L67 now |
|---|---|---:|---:|
| straight: up and down | 0.25-0.34 mm | 2.41 mm | 0.42 mm |
| straight: lateral offset | 0.01-0.05 mm | 0.31 mm | 0.29 mm |
| with steering: up and down | 0.34-0.40 mm | 1.71 mm | 0.29 mm |
| with steering: lateral offset | 0.11-0.24 mm | 1.49 mm | 0.21 mm |
| with steering: axle yaw | 0.005-0.010° | 0.303° | 0.044° |
| Wheel speed, judder | 0.02-0.34 rad/s | not measured | 0.28-0.47 rad/s |

The causes and changes:

- Upper and lower trailing arms engage only 118 mm apart at the axle, according to the estimated attachment points. The handbrake (2.3 kNm per wheel) loads them with about 19 kN. At 4.2 MN/m the axle twisted by about 2° and bounced at 9 Hz. The bushings now have 20 MN/m; the Fullsize has 15 MN/m. Their damping acts below 60 Hz, eightfold.
- The wheel hubs hung only on nodes at the wheel centre and 0.25 m ahead of it. A node behind the axle and struts between all axle nodes turn them into a rigid tube. The axle nodes weigh 82 kg in total. With the wheels, rear unsprung mass is about 170 kg, against an estimated 180 to 220 kg.
- Braking and drive torque are reacted through `torqueCoupling`, `torqueArm` and `torqueArm2`, as on the stock solid rear axle. Without these entries wheel speed juddered at 2 to 6 rad/s.
- With `brakeSpring` 150 the locked rear brake is as stiff as on the Fullsize (previously 65). The front stays at 110. At 150 the car crept at idle in D against the service brake, and the front discs reached 44 °C after 60 s.

Side effect: in round 9 the wheels twisted somewhat relative to the axle in corners and steered the car along. With the rigid axle tube it understeers somewhat more at higher speeds. At 95 km/h and 5 % steering the circle grows from 438 to 496 m (Barstow 444, Moonhawk 466, Bluebuck 643 m), at 65 km/h from 169 to 177 m. At 35 km/h it grows from 52.4 to 53.7 m, at full lock from 10.4 to 10.7 m.

### Frame

With one of the axle variants the frame tore behind the rear axle at the old obstacle at 50 km/h. Frame beams now break only at 400 kN. They still yield as in round 9 and bend permanently. The stock frames never tear.

### Verification runs

`r10-final.log`, `r10-final-{FOLD,LOOSE,FLEX,WHEEL,TOP,TURN,ROUGH,ACCEL,SLIDE}.log`. In the driving programme nothing breaks and nothing deforms permanently. The crashes with a self-powered run-up (city, frontal) hit at slightly lower speed because of the reduced torque. Offset and heavy frontal keep the speed and deformation of round 9. Over the wave at 50 km/h nothing breaks; 18 beams deform permanently.

## Round 11: Convertible top, body, windows and tyres (20 Dec 2026)

### Fit

At the rear, fabric was missing up to the body at both corners by as much as 39 mm. `meshwork.tack_fit()` measures the edge of the convertible top opening at 79 points with vertical rays onto the sheet metal (`body`). The tack strip lies 12 mm behind the edge, its centre 2 mm above the sheet metal. The export also checks between the measurement points whether the strip sits flush. Fabric, welt and strip follow the same correction. It tapers out ahead of the rear window and at the rear side window.

In the first attempt seven top nodes shifted by up to 21 mm on the next build, because `panels.py` sampled their height from the changed fabric. At 50 km/h over the wave 68 instead of 18 beams deformed permanently (`r11-hem-ROUGH.log`). `bow_surface()` now takes the bow points directly from the original top in `../modell/`. The repeat attempt gave 18 again. During folding the nodes deviate at most 9.9 mm from the planned path. Closing error 0.01 mm, largest step at a seam 0.11 mm.

The old block behind the front wheels reached to x = ±985 mm. At the top and bottom the fender already pulls in at 962 to 967 mm. The firewall now ends on both sides with a narrow flange that tapers towards top and bottom. With the door open, the test rays under the dashboard hit neither engine nor wheel arch (`r11-passung.log`). From 50 % stroke to the last measurement point at 99 %, no convertible top part intersects the body or interior.

### Fracture load

At 100 km/h at the old obstacle, the two diagonals between cowl and rear bulkhead tore first in round 10. The 1,991 regular beams of the passenger cell now hold at least 400 kN. The diagonals `c1D1L/c9D1R` and `c1D1R/c9D1L` previously tore at 61 kN. They still yield at 3.3 kN. Hinges, locks, body mounts and glass-break triggers have their own limits.

At 100 km/h over the wave the number of fractures in the passenger cell fell from 11 to 0. At 50 km/h and after drops from up to 1.6 m nothing breaks anywhere on the car. In the normal driving programme no beam deforms permanently. The windshield cracks in the three heavy impact tests; in the parking bump and city crash it stays intact. Test logs: `r11-final.log`, `r11-final-{FOLD,ROUGH,FLEX,LOOSE,WHEEL,TURN,SLIDE,ACCEL,TOP}.log`.

### Materials

`assets.py` used `prefix` for the start of an XML line and for the texture path. As a result the last UV tag of the windshield stood in front of the whitewall texture filename. All four tyres now use `eld76_r11lr78` with `/vehicles/eld76_cadillac/eld76_lr78.color.png`. Before writing the material file, the export checks the directory and existence of all textures.

On break, the outer and inner surfaces of all six windows switch to `eld76_r11cracks`. The greyscale map `eld76_fracture_o.data.png` takes over the alpha channel of the crack image. Between the cracks the opacity is 56/255 (22 %). The headlights continue to use their own break material.

### Vehicle selection

`spiel --both` checks in both mod directories that only `L67.pc` is installed. In the standard profile the vehicle selection reports one configuration (`subElementCount = 1`). The same L67 also sits first in the recently used vehicles (`recentIdx = 1`). BeamNG shows this group independently of the model catalogue. In the display options of the vehicle selection it can be hidden for all vehicles (`showRecentMode`).

## Round 12: Cockpit, interior colours, license plates and articulation (20 Dec 2026)

### Speedometer and steering wheel

The dial centre sits about 46 mm lower. The insert is 213 mm wide and fits with its chrome rim between the padded sides of the dashboard. A bezel in the dashboard colour closes the old opening. From the unchanged driver camera, all 125 test rays hit the dial when driving straight ahead. The speedometer needle is part of the texture.

The original steering wheel also contained the steering column tube, the ignition lock and a second gear selector. `meshwork.steering()` separates the housing at the bearing. `column_case` stays still when steering. The separate selector remains; the duplicate is removed. The rim was oval, offset by 5.5 mm and slightly tilted. `true_grip()` measures the outer radius in shaft coordinates every two degrees and corrects it to 173.5 mm. On the exported DAE the check in one-degree steps gives a 0.22 mm difference between largest and smallest radius.

On the interior mirror, 25 of the 80 triangles of the mirror surface carried black plastic material, the remaining 55 chrome. Now the whole surface uses `mirror_F` from the game; the housing is black. The mirror camera hangs on the window frame. The reflected ray from the driver's eye through the mirror centre hits the rear window 5 mm beside the vehicle centreline. The rendering with `Detailed Mirrors` must be checked in the graphics client.

### Interior trim

In the parts menu under `Interior Color` are the eleven leather combinations of the L67. With `Custom`, colour 2 determines the leather and colour 3 the dashboard, steering column, steering wheel rim and carpet. The colour presets are named `Leather - …` and `Trim - …`. The car starts with `Custom` in Antique Light Buckskin. With a fixed trim code the factory colours apply regardless of the two colour sliders.

| Code | Sierra leather | Contrast with white leather |
|---|---|---|
| 022 | White | Dark Blue |
| 072 | White | Dark Firethorn |
| 112 | White | Black |
| 312 | White | Dark Blue-Green |
| 152 | Antique Light Gray | |
| 192 | Black | |
| 242 | Antique Light Blue | |
| 322 | Antique Dark Blue-Green | |
| 532 | Light Ivory-Gold | |
| 642 | Antique Light Buckskin | |
| 712 | Antique Dark Firethorn | |

The combinations come from the 1976 Cadillac brochure (not included, see `docs/sources.md`), the codes from the [Cadillac & LaSalle Club table, page 2](https://rrrclc.org/wp-content/uploads/2014/05/19761.pdf). The RGB values in `paints.py` are approximations from photographs.

### License plates

`Front License Plate` and `Rear License Plate` use the US plate `licenseplate` from the game. The front one hangs on the bumper, the rear one on the body in front of the fuel door. Both sit 3 mm in front of the mounting plate. Under `License Plate Design` the chosen design applies to both plates. Without a selection BeamNG uses the map's design.

### Articulation

`ramp.lua` drives at most 0.65 m/s with the front left wheel onto a ramp with a 10 % gradient. On the 160 mm high plateau the car stands still for 1.8 s before the measurement. The script measures the wheel centres relative to the respective frame cross-section and subtracts the static position on level ground. The left/right difference per axle shows how much of the articulation each axle takes. Tyres and frame also give way.

At the front the spring shortened by about 1.03 mm per millimetre of wheel travel in bump. The old calculation with 0.65 gave a far too stiff spring. The rate drops from 86 to 34 N/mm, compression damping from 10.5 to 4.4 kNs/m. At the rear the springs act 462 mm from the centre; the wheels sit at 808 mm. In articulation that gives only about 0.57 mm spring travel per millimetre of wheel travel. In addition, the front anti-roll bar has a 190 mm lever, the rear 700 mm. The torsional rates are now 150 and 9,000 Nm/rad instead of 600 and 400. The aim is a slightly front-biased roll stiffness according to `../docs/02-driving-characteristics-and-simulation.md`. The rates are estimates.

| Plateau | Front difference | Rear difference | Front share |
|---|---:|---:|---:|
| Round 11 (`r12-reference11-ramp.log`) | 13.0 mm | 151.4 mm | 7.9 % |
| Round 12 left (`r12-final-RAMP.log`) | 66.2 mm | 91.5 mm | 42.0 % |
| Round 12 right (`r12-right.log`) | 66.2 mm | 91.5 mm | 42.0 % |

In the front-left test the left front wheel compresses 27.8 mm, the right extends 38.5 mm. At the rear the left wheel extends 43.9 mm and the right compresses 47.6 mm. All four wheels remain loaded. For the counter-test `r12-right.lua` shifts the test rig 1.64 m to the right.

### Correction of the wave test rig

`spawnObject2` places the reference node at the specified height. In the old setup this node stood at -0.30 m in the model and at 0 m in the test. The approach therefore floated at +0.30 m and the crest lay at +0.38 m (`r12-bumpheight.log`). Now all four reference nodes are below the road surface. Both test rigs check the actual heights in world coordinates.

On the corrected wave from 0 to 80 mm no beams break at 50 and 100 km/h in either round 11 or round 12. Both windows stay intact. At 100 km/h the largest permanent length change is 0.8 mm in round 11 and 0.6 mm in round 12 (`r12-reference11-rough.log`, `r12-final-ROUGH.log`).

### Verification runs

In the driving programme with full braking, slalom and jump no beam breaks. The largest permanent length change is 0.22 mm. In the cornering test at 65 km/h and 10 % steering input the maximum roll angle rises from 1.61 to 3.13 degrees. The driven diameter falls from 177 to 146 m. The L67 takes 12.0 s to 100 km/h and 18.3 s for the quarter mile. After 80 s it runs 181.1 km/h. The convertible top closes with a 0.03 mm deviation.

The console client loads all eleven interior trims with the Utah plate at the rear and the front plate deselected. With the default configuration both plates hang on the correct nodes. Logs: `r12-trim.log`, `r12-cockpit.log`, `r12-final.log` and `r12-final-{RAMP,ROUGH,TURN,WHEEL,SLIDE,FLEX,LOOSE,FOLD,ACCEL,TOP}.log`.

## Round 13: Front suspension, speedometer needle, dial position, steering column, parade boot, welt and top well (20 Dec 2026)

The body structure is unchanged. Changed are the pivot points and stops of the front suspension (Front suspension section). All driving tests were therefore run again.

### Front suspension

Over a hill the right front wheel folded under. `hill.lua` reproduces this: the right wheels roll over a 250 mm high hill with 1.2 m long ramps. At 30 km/h the wheel steered by itself by 8.4° and tipped by 7°. At 50 km/h it compressed 177 mm, 68 mm beyond the bump stop. Nothing broke or deformed. The cause was geometry.

Both control arms lay almost horizontal in design position, the upper one being the shorter. In droop the wheel therefore tipped inwards just as in bump: -7.3° camber at 107 mm droop. The tie rod (300 mm, inner point from `hardpoints.json`) did not lie on the line of the arms. At 107 mm droop the wheel therefore steered by itself by 8.5°. In roll both wheels steered along by about 0.7 to 1° towards the inside of the corner. The values come from the kinematics of the JBeam nodes (check in `cockpit.py`).

New geometry:

- The inner pivot points of the upper control arms are 20 mm lower.
- The inner tie rod point is 33 mm further out and 1.9 mm higher than in `hardpoints.json`; the tie rod is 267 instead of 300 mm long.
- Full lock: 28° at the outer wheel and 34° at the inner wheel, previously 34.8 and 34.4°. To achieve this the steering actuator retracts 76.4 mm and extends 83.0 mm, at the same speed in m/s as before.
- Joints at the knuckle, wheel position in design position, spring and damper are unchanged.

| | before | now |
|---|---:|---:|
| Toe change -90 to +160 mm | up to 8.5° | at most 1.5° |
| Camber at 90 mm droop | -4.1° | -0.2° |
| Camber at 63 mm bump | -0.3° | -1.7° |
| Camber at 96 mm bump | -1.0° | -3.2° |

#### Full lock on a slope

Even after the first correction the wheels folded under when pulling away on a hill with the steering turned. `lockstart.lua` launches from standstill at full throttle and full lock, on level ground and on 15 and 25 % grades (60 × 60 m), to both sides. On a 15 % grade the outer wheel turned to -101° and tipped by 13° without anything breaking (`r13-lock-r13b.log`). The cause is kinematics: at full lock the outer wheel steers along further as it droops. At 90 mm droop the steering passes through its toggle point and snaps into the second position with the same tie rod length. With the tie rod from `hardpoints.json` this point lay at 120 mm, with the first correction of this round at 90 mm.

The remedy is the tie rod point position together with the smaller outer steering angle. At 28° full lock the outer wheel reaches the toggle point only at 135 mm droop; the inner wheel at 34° does not reach it even after 165 mm. In addition there is a fixed front droop stop after 75 mm; previously it was 95 mm with a soft limit spring. Over the hill the wheel therefore no longer hung down 125 to 130 mm, but at most 89 mm. A single steering stop between knuckle and lower control arm did not work: the camber change over wheel travel alters its length more than the difference between full lock and toggle point.

| `lockstart.lua`, maximum steering angle | before | now |
|---|---:|---:|
| level, outer wheel | 37.1° | 29.2° |
| 15 %, lock right | 101.2° (folded under) | 30.2° |
| 15 %, lock left | 44.2° | 30.2° |

On a 25 % grade the car does not move off with full lock, before as now.

#### Stops

The bump stop gets a second, hard stage from 115 mm wheel travel. In BeamNG 0.41 the limit spring of bound beams acts at only a fraction of its nominal value: measured, 1.5 MN/m nominal gave about 235 kN/m, the first stage (390 kN/m) about 100 kN/m. The second stage therefore has 5 MN/m nominal, the droop stop 3 MN/m.

| `hill.lua`, right front wheel | Wheel travel | Droop | Toe | Camber |
|---|---:|---:|---:|---:|
| 30 km/h before (`r13-hill0.log`) | 144 mm | 113 mm | 8.4° | 7.3° |
| 30 km/h now (`r13-final-HILL.log`) | 131 mm | 89 mm | 1.4° | 6.2° |
| 50 km/h before | 177 mm | 116 mm | 7.8° | 7.1° |
| 50 km/h now | 142 mm | 89 mm | 1.6° | 8.1° |

The camber at 50 km/h now comes from bumping on the stop, no longer from steering. The values in `hill.lua` also include the compliance of links and frame.

#### Effects on handling

- Without the roll steer the car understeers more at speed. At 65 km/h and 10 % steering it drives a circle of 204 instead of 146 m, at 95 km/h and 5 % one of 622 instead of 416 m. The Bluebuck drives 216 and 643 m here, the Moonhawk 156 and 466 m. The roll angle at 65 km/h is 2.2°, against 2.3° for the Bluebuck.
- At full lock the driven circle grows from 10.6 to 11.8 m. I found no documented turning circle for the original. The 28° outer angle is an assumption.
- In `RAMP` the front suspension takes 43.5 % of the articulation (previously 42.0 %).
- Over the wave at 50 and 100 km/h nothing breaks, and nothing deforms permanently. In the drop tests nothing breaks. Because of the shorter wheel travel, however, more beams deform permanently: from 1 m, 8 instead of 0 (largest change 8.9 instead of 5.0 mm at the cowl), from 1.6 m, 40 instead of 29 (11.2 instead of 8.0 mm, A-pillar).
- Handbrake: the yaw with steering drops from 0.043 to 0.009°.

### Steering column

The sleeve in the dashboard (`column`, bore 63.2 mm, outside 89 mm) sat 5.0 mm towards the driver's door and 4.6 mm higher than the column tube (63.2 mm). The tube sat in its wall on one side; on the other a gap of up to 6.8 mm remained. `meshwork.py` shifts the sleeve across the steering axis. In the exported DAE the centres of tube and sleeve are now 0.05 mm apart.

### Speedometer

From the driver camera the dial sloped down to the left by 2.5 to 2.9°. Of this, 0.8° was roll of the unit. The rest came from yaw: the unit followed the dashboard's arc by 6.4°, the passenger side sitting 23 mm further forward. Now it stands square to the car and horizontal; the tilt is unchanged. The back wall of the recess still follows the arc, from -22 mm on the passenger side to +1.9 mm on the driver side relative to the dial. The unit therefore sits 6 mm closer to the driver, with a black box 35 mm deep behind it.

The needle is now a prop (`eld76_r13needle`) and replaces the painted one. The nine major tick marks of the dial point to a common point 24.6 mm below the lower edge of the dial face. The axes of the marks miss it by at most 0.16 mm. The needle rotates about this point. The scale is non-linear: 0 to 10 mph cover 6.1°, then 15 to 18° per 10 mph, up to 85 mph a total of 127.6°. `eld76Motion.lua` converts `wheelspeed` via this table into the `eld76_speedo` angle and damps with 0.15 s.

As in the car, the needle is visible only in the 7.7 mm high strip between the tick marks and the chrome rim. The printed dial face lies in front, the strip with the odometer 3 mm behind it, and the needle runs between them. Below the rim a black bar at the position of the PRNDL indicator hides the lower end of the needle. It is cut out around the steering column. The bezel above projects in front of the needle tip up to 42 mm above the dial centre. The painted needle has been retouched out of the texture (`eld76_r13dial.color.png`). Dial, needle and lighting have new material names so that a running game reloads them.

On rotation direction: with right lock the console client reports `electrics.steering = -285°`. The steering wheel turns correctly in the game with `rotation z = 1`. A prop in this frame therefore turns counter-clockwise from the driver's view for a positive value. The needle therefore has `z = -1`. This has not yet been checked on screen.

In the console client the needle sits at -47.3° at 29 km/h, at +13.7° at 86 km/h, at +38.2° at 109 km/h and at -63.96° after stopping. At a constant 52.05 km/h it reads 51.5 km/h. According to the reported wheel speed (52.7 km/h) it should sit 1.3° further on. The cause has not been investigated.

### Parade boot

Since round 8 the parade boot is 60 % higher than in the original model. The stretch also affected the edge. Next to the rear seat it therefore stood 14 to 35 mm above the belt strip, and the interior was visible beneath it. Now the edge keeps its original height on the outer 10 mm. Its underside lies at least 1.1 mm below the belt strip at the outer edge. The parade boot reaches full height 210 mm inside the edge. The narrow side pieces next to the rear seat stay close to the original model; the bulge lies behind the seat back.

`shell.py` previously placed deck nodes on the built parade boot. For the nodes it now uses the round 8 shape. Otherwise 15 nodes would have sunk by up to 44 mm and 925 beams would have received different rates.

### Top well

With the convertible top closed one could see into the boot behind the rear seat back. The boot lining forms the front wall and parts of the side walls; a floor was missing. `meshwork.well()` adds a black vinyl liner (`eld76_r13well`):

- floor at z = 0.87 m, 27 mm below the folded package and above the wheel houses
- rear wall below the deck lip
- side walls behind the lining

The parts are visible from both sides. The top edges of the walls follow the body at a 10 mm clearance. A fixed edge at 0.935 m stood 12 mm above the quarter panel at the rear corner and was visible from outside as a black triangle. Along the whole folding path the collision check in `ansicht.py` reports no intersection (`r13-kollision.json`). From above, the lowest visible surface in the well is now at 0.87 m instead of on the boot floor at 0.53 m.

### Welt (piping)

The welt (`eld76_welt`) on the parade boot and on the convertible top was fixed to Buckskin. It is now called `eld76_r13welt` and follows the leather colour: with `Custom` colour 2, with the factory codes their leather. As in the original model it is darker than the leather by a factor of 0.66.

### Verification runs

`cockpit.py` additionally checks:

- dial edges horizontal and square to the car, deviation below 0.02 mm
- pivot point and tick angles, re-determined from the original texture, against the tables in `meshwork.py` and `eld76Motion.lua` (0.05°)
- visible needle length at 0 to 85 mph
- retouched texture
- needle prop
- concentricity of tube and sleeve
- position of the parade boot edge

- front suspension kinematics: toe change below 1.6°, no negative camber below -0.5° in droop, no toggle point at full lock up to 130 mm droop
- top well closed when seen from above, liner at least 9.5 mm below the body

`probe.lua` checks the needle prop and outputs `speedo` while driving. In the driving programme no beam breaks; the largest permanent length change is 0.24 mm. All eleven trims load, the convertible top closes with 0.03 mm. Logs: `r13-final.log`, `r13-trim.log`, `r13-cockpit.log` and `r13-final-{HILL,LOCK,RAMP,ROUGH,TURN,WHEEL,SLIDE,FLEX,LOOSE,FOLD,ACCEL,TOP}.log`.

## Known limitations

- In the city crash the left indicator in the bumper broke in round 9. In round 10 the car hits slightly slower there; the indicator stays intact.
- When sliding with the handbrake, the rear axle yaws more going straight than on the stock cars: 0.044° instead of 0.001 to 0.002°. With steering it lies at 0.009°, within the stock range (0.005 to 0.010°).
- Under braking in `flex.lua` the inner knuckle point at the rear left moves up to 100 mm relative to the frame centre, at the front up to 80 mm (round 12: 67 mm). The values also include pitch and roll motion from the preceding steering manoeuvre.
- The connecting beams of the radiator plate and lamp buckets trigger the headlights when the grille moves about 45 mm against the plate.
- Only the game shows whether lights, steering wheel, chrome and glass look right on screen.
- Rotation direction, lighting and the look of the speedometer needle have been checked only in the console client and in Blender.
- Where the old needle was painted on, a barely visible lighter stripe remains on the dial.
- The limit springs of bound beams (`beamLimitSpring`) act in the console client at only 15 to 30 % of their nominal value. The stops are tuned by measurement, not by nominal value.
- The pivot points of the front suspension are derived from kinematics, not from factory data. The control arm and tie rod meshes follow the nodes; their inner ends still sit at the old points.
