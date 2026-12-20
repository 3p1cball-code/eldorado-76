# 1976 Cadillac Eldorado — 3D Model and BeamNG Implementation

This document ranks the references by how useful they are for modeling and provides the data needed to build the JBeam vehicle. All values in the tables without a source are starting values or estimates; the documented factory data is in document 1.

## 1. Which reference for what

| Purpose | Best reference in the folder | Limitation |
|---|---|---|
| Overall proportions, silhouette | `bilder/blueprints/05_Referenzblatt_Abmessungen_1976_Eldorado.jpg`, `bilder/exterieur/03…` and `07…` (side profiles), `01`, `02`, `04…` (three-quarter views), `05`, `06` (front/rear) | Photos are perspective views; the reference sheet is a photo plate labelled with the factory dimensions, not a dimensioned drawing |
| Blueprint sides/front | `bilder/blueprints/01_blueprint_1976_coupe_side_front_getoutlines.gif` (885 × 155 px) and the three previews | too low resolution for details; vector blueprints are paid (links in `quellen/BILDNACHWEISE.md`) |
| Exterior details (grille, headlights, bumper, tail lights, hubcaps, trim mouldings, fender skirts, door handles, hood ornament) | `bilder/detail/`, studio photos `bilder/exterieur/01…46` | 1976 has the Cadillac lettering on the hood edge, not in the grille; do not confuse with 1975 or 1977/78 |
| Coupé roof and C-pillar | `bilder/exterieur/31…46` (studio, white and black coupé) | The white coupé from the BaT photo set has standard fender skirts and a light-colored roof; the black coupé shows the vinyl covering |
| Convertible with top closed | `bilder/exterieur/21…24`, `51` as well as `bilder/karosserie/04…06` | Photos show several colors and slight manufacturing tolerances |
| Interior, dashboard, seats, door panels | `bilder/interieur/01…41` | Light leather trims dominate; switch layout may differ slightly by trim level |
| Top mechanism and top well | `bilder/karosserie/16`, `17` (factory drawings), photos `bilder/interieur/28`, `31`, `32`, `bilder/karosserie/05` | Top movement in video `videos/02…` |
| Engine bay and engine | `bilder/motor/01…08`, `10…15`; video `videos/03_unterboden_und_motorraum.mp4` (engine bay from about minute 2:00) | The air cleaner partly covers the carburetor and distributor; add parts underneath from the drawing |
| Chassis and underbody | `bilder/fahrwerk/01…12` (photos), `10…29` (factory drawings) | Photos show a clean, partly restored vehicle; dimensions of the attachment points are missing |
| Body attachments, panel gaps | `bilder/karosserie/10…17`, `bilder/fahrwerk/28`, `29` | The panel gap table is a specification table, not an actual measurement |
| Contemporary equipment and colors | `bilder/prospekt/01…08`, `docs/1976_Cadillac_Full_Line_Prestige.pdf` | Brochure photos are retouched and partly show other trim variants |

## 2. Exterior modeling checklist

### Proportions and basic body

- **Dimensions**: length 5,692 mm, width 2,027 mm (without mirrors), height 1,374 mm, wheelbase 3,208 mm, track front/rear 1,618/1,615 mm. Tires LR78-15, outer diameter approx. 730 mm, rim 15 × 6 JK. The car is extremely long (length : height ratio ≈ 4.14 : 1) with a long hood, a cabin set far back and a long rear body.
- **Beltline**: almost horizontal, rising slightly toward the rear; the door is very long. On the side profile `bilder/exterieur/03…` and `07…`, the front edge of the door is just behind the front wheel and the rear edge is ahead of the rear wheel. The crease/trim moulding runs at half height along the entire side.
- **Overhangs**: long at both the front and the rear, typical of 1970s luxury-class cars; the rear carries the large chrome bumper and the vertical tail lights.
- **Coupé**: fixed roof with a wide C-pillar, a large rear side window and a nearly vertical rear window; roofline and C-pillar from `bilder/exterieur/34`, `38`, `40`, `45`, `46`. Optional vinyl covering over the entire roof.
- **Convertible**: windshield frame as a single chrome frame without a fixed roof; with the top open, the top well behind the rear seat is visible and the body tapers off flat toward the rear. With the top closed, a steep fabric top with a large glass window and chrome strips on the top well cover (`bilder/exterieur/21…24`, `51`).

### 1976-specific details that are easily confused

1. **Front**: egg-crate grille with fine rectangular openings and a chrome frame; the "Cadillac" lettering sits on the front hood edge above the grille, not in the grille. The hood ornament stands on a slanted base in the middle of the hood. Two rectangular headlights per side, each pair in a shared rectangular chrome frame. Below the headlights is the large chrome bumper with vertical bumper guards; the orange turn signals sit in the bumper below the headlights, not in the fenders.
2. **Rear**: vertical tail lights in chrome bezels on the rear corners, with the large chrome bumper between them; the fuel filler door hides behind the rear license plate. "Eldorado" lettering on the rear fender; for emblems and crests see `bilder/exterieur/06_conv_elfenbein_serie_hinten_offen.jpg`, `bilder/detail/05_ruecklicht_rechts_schriftzug.jpg` and `bilder/detail/19_schriftzug_eldorado.jpg`.
3. **Wheels and fender skirts**: 15-inch steel rims with large full hubcaps (chrome with the Cadillac crest and a colored inner ring depending on the paint) and whitewall tires. The rear wheel arches are covered by painted, removable fender skirts that sit against the fender at the top (`bilder/detail/07…09`, `bilder/karosserie/02`). Without the skirt, the rear wheel is almost completely visible.
4. **Trim mouldings**: chrome strip along the side at half height, chrome window frames, chrome-plated door handles with push button, outside mirrors with "Cadillac" lettering on the back (driver and passenger side), radio antenna on the right front fender (visible in the photos).
5. **Bumpers**: 5-mph energy absorbers with chrome-plated vertical guards at the front (see `bilder/detail/14`, `15`, `24`) and the large chrome bumper at the rear. The vertical chrome guards are part of the 1976 look and must not be omitted.
6. **Panel gaps**: specification values in `bilder/karosserie/15_Spaltmasse_Karosserie_Eldorado_ShopManual.jpg` (doors, hood, trunk lid). For a clean 3D model, do not make the gaps too narrow; typically 3–6 mm.

### Convertible top and top well

- Closed: fabric cover over the linkage, tensioned with tension bows; glass rear window with a black seal on the outside; typical tension creases are visible in the side folds of the fabric (`bilder/exterieur/21…24`). The top mechanism (`bilder/karosserie/16`, `17`) is suitable for an animated opening/closing movement or at least for the position of the top well.
- Open: the top lies completely in the well behind the rear seat; the cover (round part according to the photos) and the edge of the top well are visible (`bilder/interieur/22`, `23`, `31`, `32`).
- For BeamNG, a second state (open/closed) with changed mass and drag is sufficient at first; a real top animation is optional and elaborate.

## 3. Interior modeling checklist

- **Dashboard**: continuous horizontal line, padded upper edge, continuous wood applique below; on the left the driver instrument cluster, in the center the radio and automatic climate control, on the right the glovebox with wood trim and air vents. The photos `bilder/interieur/02…06` and `38`, `39` show the layout from several perspectives.
- **Steering wheel**: three spokes (two at the sides, one at the bottom), rim with a wood finish, large round hub with the Cadillac crest; the hub is formed as one unit with the horn ring (`bilder/interieur/07`, `08`). The automatic selector lever sits on the steering column behind the steering wheel.
- **Center console**: between the front seats there is only the narrow transmission cover with the folding armrests; the selector lever stays on the steering column. There is no center console with a selector lever. Below the dashboard is a storage compartment with an ashtray.
- **Seats**: two "Dual Comfort" seats at the front, each with its own backrest, wide seat cushions, headrests and folding armrests in the middle; seat surfaces in leather with decorative stitching (pattern in `bilder/interieur/12…14`, `25`, `26`, `36`). At the rear a continuous bench with two headrests and a center armrest (`15…17`, `30`).
- **Door panels**: a wood strip with chrome handle and window switches at the top, a leather area below it and carpet at the bottom; speakers are not clearly identifiable in the photos, so omit them or suggest them subtly. Passenger door with lock knob and release handle (`19…21`, `33`).
- **Footwell**: carpet, rubber mat, foot-operated parking brake on the left; the accelerator is a narrow pendant pedal and the brake a wide rectangular pedal (`bilder/interieur/34_boden_teppich.jpg`, `26_sitze_blau_weiss_vorn_2.jpg`).
- **Trunk and top well**: spacious trunk with a flat floor. The photos `22_kofferraum_geoeffnet.jpg` and `23_kofferraum_detail.jpg` show the round cover in the top well recess and the accessories; for the model, the well and the partition wall to the rear seat matter.
- **Colors**: ivory/cream and brown shades with light leather, blue with white leather, black with light leather. Choose one uniform interior color and bring out the contrasts cleanly (medium-brown wood, chrome, black instruments).

## 4. Engine, chassis and underbody modeling checklist

- **Engine bay**: the 500 fills the engine bay almost completely. At the top, the round air cleaner housing with its forward-facing snorkel dominates; below it sit the carburetor and intake manifold, at the front right the alternator, at the front left the power steering pump with pulleys, on the right the A/C compressor (blue housings in the photos are due to restoration, not factory color), at the front the large radiator with fan shroud and expansion tank. On the firewall sit the Hydro-Boost unit and the master brake cylinder. The photos `bilder/motor/01…07` show the installed position; the drawings `bilder/motor/10` and `11` show the engine without accessories.
- **Exhaust and tank**: two downpipes from the engine running rearward to a single converter, then an intermediate pipe, a transversely mounted muffler behind the rear axle and a resonator with tailpipe. The photos `bilder/fahrwerk/03…06` show the exact location; the exploded drawing `bilder/fahrwerk/26` names all parts. The tank sits flat under the trunk, and the filler neck is behind the license plate.
- **Front axle**: from below, the lower control arms, torsion bars, stabilizer bar, drive shafts with CV boots and the differential housing are visible (`bilder/fahrwerk/01`, `02`, `07…11`). The manual describes the front discs as 11-inch; whether ventilated or solid is not stated in the pages evaluated. The photos show the discs from the inside; for the model the shape with a single-piston floating caliper is sufficient.
- **Rear axle**: live axle without its own differential; the tube axle carries the brake discs with calipers and the trailing arm mounts at its ends. Coil springs sit between axle and frame, the air shock absorbers (Superlift) at an angle inward/upward. Drawing `bilder/fahrwerk/14`.
- **Frame and underbody**: fully boxed frame with crossmembers; underbody with floor pans, exhaust, tank and strut rods. For BeamNG, the frame structure is also useful for the collision and deformation structure: front and rear frame rails, rocker panels, crossmembers, body mounts.

## 5. Data sheet for the JBeam vehicle

### Mass and geometry

| Parameter | Value |
|---|---|
| Total mass (starting value) | 2,350 kg (convertible, full tank, without driver); with driver approx. 2,430 kg |
| Axle load distribution | 58 % front / 42 % rear (estimate, approx. 1,363 kg / 987 kg) |
| Center of gravity height | approx. 0.57 m (estimate) |
| Longitudinal position of center of gravity | approx. 1.35 m behind the front axle (42 % of the wheelbase from the rear) |
| Wheelbase | 3.208 m |
| Track front / rear | 1.618 m / 1.615 m |
| Tires | LR78-15, unloaded radius 0.365 m, maximum section width 0.244 m, static loaded radius 0.323 m (comparison tires see `modell/README.md`) |
| Yaw inertia | approx. 6,000 kg·m² (estimate) |
| Tank | 104 l, behind the rear axle under the trunk |

### Engine (500 V8, carburetor, 190 hp)

Idle 600 rpm, power peak 3,600 rpm, redline/rev limiter approx. 4,600 rpm (estimate from the power drop-off; no factory value in the folder). The following curve is **interpolated** from the documented data points (488 Nm at 2,000 rpm, 142 kW at 3,600 rpm) and typical naturally aspirated engine curves:

| Engine speed (rpm) | Torque (Nm) | Power (kW) | Power (hp) |
|---|---|---|---|
| 600 | 340 | 21.4 | 28.6 |
| 800 | 400 | 33.5 | 44.9 |
| 1,000 | 430 | 45.0 | 60.4 |
| 1,200 | 455 | 57.2 | 76.7 |
| 1,500 | 475 | 74.6 | 100.1 |
| 2,000 | 488 | 102.2 | 137.1 |
| 2,500 | 475 | 124.4 | 166.8 |
| 3,000 | 430 | 135.1 | 181.2 |
| 3,600 | 377 | 142.1 | 190.5 |
| 4,000 | 320 | 134.0 | 179.7 |
| 4,400 | 270 | 124.4 | 166.8 |
| 4,600 | 235 | 113.2 | 151.8 |

For the EFI version, raise the curve by about 12–15 % and bring it to 542 Nm at 2,000 rpm and 160 kW at 3,600 rpm. The engine is naturally aspirated without boost; the torque converter characteristic of the automatic should account for the low engine speed level (idle approx. 600 rpm, avoid stalling when pulling away).

### Transmission and driveline

| Parameter | Value |
|---|---|
| Type | Automatic transaxle THM 425, 3 gears, torque converter |
| Gear ratios | 1st gear 2.48; 2nd gear 1.48; 3rd gear 1.00 |
| Final drive | 2.73 : 1 (hypoid bevel gear) |
| Overall ratios | 6.77 / 4.04 / 2.73 |
| Reverse gear | approx. 2.0–2.1 : 1 (assumption from the THM-400 family, not documented in the folder) |
| Drive | front-wheel drive, open differential, half shafts with CV joints |
| Tire radius | 0.365 m |
| Speed at 2,000 rpm | 40.6 / 68.1 / 100.8 km/h (1st/2nd/3rd gear) |
| Speed at 3,600 rpm | 73.2 / 122.6 / 181.5 km/h |
| Shift points part throttle (reference values, Cadillac automatic) | 1→2 approx. 24 km/h, 2→3 approx. 48 km/h |
| Shift points full throttle (reference values) | 1→2 approx. 71–77 km/h (approx. 3,500–3,750 rpm), 2→3 approx. 124–134 km/h (approx. 3,650–3,950 rpm) |

The shift points come from the Cadillac manual for the THM-400 series (page 7-1) and must be transferred to the THM-425 calibration; they match the power peak at 3,600 rpm well. Kickdown: downshift 1–2 gears under heavy throttle, converter slip approx. 1,800–2,200 rpm (estimate).

### Chassis, steering, brakes, aerodynamics

| System | Starting values |
|---|---|
| Front axle | Double wishbone, torsion bar springs; wheel rate approx. 35 N/mm, suspension travel approx. 120–150 mm |
| Rear axle | Live axle, four trailing arms, coil springs, stabilizer bar; wheel rate approx. 24 N/mm, suspension travel approx. 110–140 mm |
| Dampers | Damping ratio ζ = 0.25–0.35; rebound 1.2–1.5 × compression |
| Stabilizer bars | front approx. 55–60 % of roll stiffness, rear correspondingly softer |
| Steering | 20 : 1 center, 16 : 1 lock; max. wheel angle approx. 33–36°; turns lock-to-lock 3.2–3.6 |
| Brakes | 4 discs, 11-inch; brake torque front approx. 3,500 Nm, rear approx. 1,800 Nm per wheel; balance 65–70 % front; no ABS |
| Aerodynamics | c_w ≈ 0.52, A ≈ 2.37 m², c_w·A ≈ 1.23 m²; slight lift at the front or neutral |
| Top speed | approx. 180 km/h |
| 0–100 km/h | approx. 11.5–12.5 s (period tests: 10.9–11.4 s to 60 mph) |

## 6. Implementation notes for BeamNG

### Structure and slots

- **Drivetrain**: engine longitudinal at the front, torque converter, chain to the offset transmission input, three-speed automatic, open differential at the front. For the simulation, initially merge the chain with the transmission input. The final drive ratio is 2.73 : 1, the overall ratios in the three forward gears are 6.77 / 4.04 / 2.73.
- **Front suspension**: double wishbone with torsion bar spring (in JBeam as a spring with a suitable curve and lever ratio), stabilizer bar, shock absorbers. The photos and the exploded drawing `bilder/fahrwerk/10` provide the approximate attachment points; plausible values suffice for the first tests, then reconcile them with ride height and toe data.
- **Rear suspension**: live axle as one rigid component (axle, no differential housing, brake discs and knuckles integrated), located by four trailing arms (two upper, two lower) and a stabilizer bar. The axle must move as a whole in JBeam; attach struts/coil springs and dampers separately.
- **Body and deformation**: represent the ladder frame as the main structure (frame rails, crossmembers, rocker panels) with stiff beams, and the outer skin with softer deformation beams and the known panel gaps. Model the body mounts (No. 1–7) as compliant connections between frame and body; this gives the typical separate construction of frame and body.
- **Convertible top**: two states (open/closed) with different mass (top and mechanism approx. 60–90 kg, estimate) and different c_w are the pragmatic starting point. An animation of the top movement is possible but not necessary for physics and driving behavior.
- **Automatic level control**: optional as simple height control; for the start, the correct ride height is sufficient. If modeled, time constant 4–18 s, limited adjustment travel, no effect on spring rate.
- **Brakes**: four disc brakes with front/rear brake torque as in the table; fade via a temperature factor or friction decreasing with load. Hydro-Boost can be modeled as constant brake boost; the pressure accumulator is dispensable for the simulation as long as the engine is running.
- **Steering**: power steering with a fixed ratio curve (20 : 1 center, 16 : 1 lock) and low self-centering; model the steering damper via higher damping.
- **Tires**: high sidewall height, friction coefficients dry 0.85–0.95, wet 0.55–0.65. The original whitewall tires are not sports tires; do not give them too much grip.

### Collision and damage model

- Front: massive chrome bumper with energy absorbers, behind it radiator, frame horns and engine. A low-speed impact should hit the bumper and absorbers first, a higher-speed impact the frame and engine bay.
- Rear: bumper, trunk, tank and live axle. The tank sits under the trunk behind the axle; in severe rear impacts this is a risk that can be indicated in the damage model.
- Sides: very long doors, rocker panels and frame; the frame structure contributes significantly to stiffness.
- The convertible has no roof frame above the occupants; torsional stiffness is lower than on the coupé. Account for the missing roof connection in the structure, i.e. make the connection between windshield frame and rear body softer than on the coupé.

## 7. Open measurement points before fine-tuning

1. Weigh front and rear axle loads (with a half-full tank, without driver) and determine the weight distribution from them.
2. Measure the spring rate of the torsion bars and coil springs; record front and rear ride height as well as suspension travel.
3. Record damper curves (rebound/compression) or derive them from a comparable damper.
4. Measure the attachment points of control arms, torsion bars, trailing arms, tie rods and stabilizer bars at the axle (3D scan or manual measurement).
5. Measure steering angle, turning circle and steering wheel turns.
6. Measure brake balance and braking distances (cold and warm); check Hydro-Boost pressure and pedal curve.
7. Estimate drag (c_w·A) from a coast-down test or a towing test; alternatively keep the estimate of 1.23 m² and check top speed against 180 km/h.
8. Validate engine power on a test rig or via acceleration measurements; the curve in Section 5 is only an interpolated starting point.

Anyone who collects these eight points on a real vehicle or from a 3D scan can replace the estimates in documents 2 and 3 and obtains a reliable simulation model. Until then, the values are a plausible, internally consistent starting basis.
