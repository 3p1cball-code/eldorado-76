# 1976 Cadillac Fleetwood Eldorado — Technology and How It Works

This document describes how the 1976 Eldorado is built and how its systems interact. It is based on the 1976 Cadillac Shop Manual, the 1976 Fisher Body Service Manual, the sales brochure, and the press kit (all in `docs/`), as well as the photos and drawings cited in the text. Where values come from the manual, the source is given directly; estimates are marked as such and are mainly collected in documents 2 and 3.

## 1. The 1976 Model Year in the Ninth Generation (1971–1978)

The ninth-generation Eldorado was a personal luxury coupé on the GM E platform with front-wheel drive. For 1975 it received the facelift with the large egg-crate grille, rectangular dual headlamps, revised bumpers, and the deletion of the concealed headlamps of the early years. For 1976 there came a new grille pattern, revised taillamps, and the Cadillac script on the front edge of the hood ahead of the grille instead of in the grille. More significant technically: for 1976 the Eldorado received standard four-wheel disc brakes; the earlier “Track Master” system (a rear anti-lock braking system that controlled only the rear wheels) was dropped.

In the 1976 model year, 35,184 hardtop coupés (Series L47) and 14,000 convertibles (Series L67) were built, 49,184 vehicles in total. 1976 was the last year of the 500-cubic-inch V8 and the last year of a factory Cadillac convertible until 1984. Cadillac marketed it as the “last American convertible”. The last 200 convertibles were the **Bicentennial Edition** in Cotillion White with a white convertible top, white leather, and a red-and-blue pinstripe. For 1977, the V8 downsized to 425 cu in replaced the 500.

Important for model selection: the coupé and convertible share wheelbase, width, drivetrain, and chassis, but differ in roof construction, convertible top, rear quarter windows, and some body mounting points (body mount No. 3 exists only on the convertible). Photos of both body styles are in `bilder/exterieur/`.

## 2. Dimensions, Weights, Fluids

| Size | Value | Source |
|---|---|---|
| Length | 5,692 mm (224.1 in) | conceptcarz, automobile-catalog |
| Width | 2,027 mm (79.8 in) | conceptcarz, automobile-catalog |
| Height | 1,374 mm (54.1 in) | conceptcarz; another source 54.2 in |
| Wheelbase | 3,208 mm (126.3 in) | conceptcarz, automobile-catalog |
| Track front / rear | 1,618 mm / 1,615 mm (63.7 / 63.6 in) | conceptcarz |
| Curb weight | approx. 5,080–5,236 lb (2,304–2,375 kg) convertible; coupé approx. 2,190–2,300 kg | conceptcarz, automobile-catalog, carfolio; values vary widely |
| Trunk | 13.6 cu ft ≈ 385 l | automotivemileposts (snippet) |
| Fuel tank | 27.5 US gal ≈ 104.1 l | Shop Manual pp. 0-17, 8-1 |
| Coolant | 25.8 US qt ≈ 24.4 l (Eldorado) | Shop Manual p. 0-17 |
| Engine oil | 5 US qt (4.7 l), 6 US qt (5.7 l) with filter change | Shop Manual pp. 0-17, 6-157 |
| Automatic transmission | dry 13 US qt (12.3 l), 5 US qt (4.7 l) with filter change | Shop Manual p. 0-17 |
| Differential (final drive) | 4 US pints ≈ 1.9 l, SAE 80W-90 GL-5 | Shop Manual p. 0-17 |

The weight figures contradict each other significantly between databases. For the simulation, a realistic value of around 2,300–2,380 kg is sensible for the convertible with a full tank; the coupé is similarly heavy because of its steel roof with insulation, and the database values of 2,190 kg seem rather low. Weighing the actual vehicle beats any database figure.

## 3. Frame, Body, and Convertible Top

The Eldorado has a separate, fully closed box-section frame (“swept torque-box perimeter type frame”) that surrounds the passenger compartment and allows a low floor. The front end carries the radiator, engine, and transmission; the front frame rails are designed for 5-mph impact loads and to accept the bumper energy absorbers. A rear crossmember behind the transmission carries the rear engine/transmission mount. On the Eldorado, two tension struts are added between frame and underbody, installed with 800–1,000 lbf preload (20–25 ft-lb at the locknut, 0.150 in shim for adjustment), which reduce vibration and drone. Drawing and dimensions: `bilder/fahrwerk/28_Rahmen_Karosserie_Zugstreben_Eldorado_ShopManual.jpg`.

The body is a separate steel body on the frame, bolted down through seven body mounts (No. 1 through No. 7). Body mount No. 3 is used only on the convertible; mounts No. 2 and No. 7 are directional (No. 2 longitudinal, No. 7 transverse). See `bilder/fahrwerk/29_Befestigungspunkte_Karosserie_Rahmen_ShopManual.jpg`.

Exterior features the 3D model must match:

- Large egg-crate grille with the Cadillac script on the front edge of the hood (1976-specific), and the standing hood ornament in front of it.
- Four rectangular headlamps in two rectangular bezels with the grille between them; below, the massive chrome bumper with vertical bumper guards. The front amber turn signals sit below the headlamps in the bumper. The bumper is a 5-mph energy-absorber system.
- Rear fender skirts that cover the upper part of the rear wheel and are removable; a removed example is shown in `bilder/karosserie/02_radabdeckung_hinten_abgenommen.jpg`, close-ups of the installed skirt in `bilder/detail/07_hinterrad_radkappe_radabdeckung.jpg` and `08_hinterrad_radkappe_detail.jpg`.
- Vertical taillamps with chrome bezels, with the large chrome bumper between them; fuel filler behind the rear license plate (`docs/1976_Cadillac_Shop_Manual.pdf`, p. 8-1).
- 15-inch steel rims with full hubcaps and whitewall tires (LR78-15); tire and rim data: 15 × 6 JK, 3.31 in offset, 5 × 5.0 in bolt circle, lug nuts 100–130 ft-lb.
- On the coupé: fixed steel roof with a wide C-pillar and large rear quarter-window area, optionally with a vinyl covering; on the convertible: fabric top with a fixed glass rear window.

### Convertible Top (Convertible)

The convertible top is an electrically powered, inward-folding fabric top. A reversible electric motor drives the actuators at the main hinges through two gear units and cables. The side roof rails are hinged at three points and fold inward; the bows and trim rods stack behind the side rails, and the tempered-glass rear window is guided by guide links and springs. The left side rail folds before the right, so the front header does not remain parallel to the ground during the operation. The top disappears completely into a short top well behind the rear seat, so the rear seat offers about as much legroom as in the closed car. It is operated by an electric switch; the top mechanism has no hydraulic circuit. Drawings: `bilder/karosserie/16_Verdeckgestaenge_Explosionszeichnung_FisherBody.jpg`, `17_Verdeckbezug_Trim_FisherBody.jpg`; photos: `bilder/karosserie/04…06`, `bilder/interieur/28…32`.

## 4. Engine: Cadillac 500 V8

### Construction

The 500 is a water-cooled 90° OHV V8 with a cast-iron block and two cylinder banks of four cylinders each. It originated in 1970 as a long-stroke version of the 472: with the bore unchanged at 4.300 in, stroke grew from 4.06 to 4.304 in, giving 500.02 cu in (8,194 cm³). Typical values from the Shop Manual (Section 6):

| Characteristic | Value |
|---|---|
| Bore × stroke | 4.300 × 4.304 in (109.2 × 109.3 mm) |
| Displacement | 500 cu in / 8,194 cm³ |
| Compression ratio | 8.5 : 1 |
| Cylinder numbering | right front = 1, left front = 2; right odd, left even |
| Firing order | 1-5-6-3-4-2-7-8 |
| Crankshaft | nodular iron, 5 main bearings (3.25 in), rod journals 2.50 in, 6 counterweights |
| Connecting rods | 6.75 in center-to-center, bearings on shared crankpin (forked) |
| Valvetrain | overhead valves in the cylinder heads, pushrods and rocker arms, hydraulic lifters, rocker arm ratio 1.72 : 1 |
| Valve lift | intake 0.457 in, exhaust 0.473 in |
| Timing chain | 48 links, 1/2 in pitch, no maintenance |
| Camshaft bearings | 5 |
| Oil pump | gear pump, right front of block, 35–40 psi running, approx. 10 psi at idle |
| Ignition | HEI (High Energy Ignition), ignition timing per manual 6° BTDC |
| Alternator | Delco 63 A standard, 80 A with trailer towing package |

The cylinder heads have one intake and one exhaust valve each. The sectional drawing `bilder/motor/11_GM_500_V8_Laengsschnitt_ShopManual.jpg` shows the layout with crankshaft assembly, camshaft, oil pump, and valvetrain.

### Output and Fuel Metering

In 1976, the 500 was Cadillac's only engine (except for the Seville with its Oldsmobile 350). In standard form with the four-barrel Rochester Quadrajet carburetor, it produced **190 hp (142 kW) at 3,600 rpm** and **360 lb-ft (488 Nm) at 2,000 rpm** (SAE net). Optionally, the 500 was available with electronic fuel injection (Bendix EFI) with **215 hp (160 kW) at 3,600 rpm and 400 lb-ft (542 Nm) at 2,000 rpm**; this version is recognizable by the fuel system with rail and injectors and was considerably more expensive. Peak torque occurs at only 2,000 rpm, peak power at 3,600 rpm; the engine is designed for low engine speeds and smooth running, not for high output. Idle speed per the adjustment instructions is 600 rpm in “Drive” (California 600–620 rpm). The 1976 engine has an electric choke whose circuit is switched through a dual-contact oil pressure switch.

The carburetor sits centrally on the intake manifold under a round air cleaner housing with a snorkel for cold-air intake; photos in `bilder/motor/01…07`. The cross-section `bilder/motor/08_motor_500_v8_querschnitt_1974.jpg` shows carburetor, intake and exhaust ports, cooling jacket, and spark plug location (a 1974 drawing, very similar in construction).

### Cooling, Lubrication, Exhaust

The cooling system holds 25.8 US qt (24.4 l) in the Eldorado. The photos show a large radiator with a plastic fan shroud and a recovery tank; the exact fan clutch is not described in the manual pages examined. The water pump is driven by the V-belt, as are the alternator, power steering pump, and A/C compressor.

Oil supply is provided by a gear pump at the right front, a full-flow filter with bypass valve, and longitudinal galleries in the block that feed the main, connecting-rod, and camshaft bearings as well as the hydraulic lifters. Oil rises through the hollow pushrods to the rocker arms. The oil pressure switch sits on the left gallery.

Exhaust (Eldorado, carbureted version): two downpipes from the exhaust manifolds that merge through an adapter into a single catalytic pellet converter; after that an intermediate pipe, a transversely mounted muffler, and a resonator with integrated tailpipe. On the right exhaust manifold sits the EFE (Early Fuel Evaporation) valve with vacuum diaphragm, which routes exhaust gas through the intake manifold when the engine is cold. The drawing `bilder/fahrwerk/26_Auspuffanlage_Eldorado_Explosionszeichnung_ShopManual.jpg` shows the exact arrangement with part numbers. The tank sits under the trunk, and the lines run forward along the right side of the frame (`bilder/fahrwerk/27_Kraftstofftank_Leitungen_ShopManual.jpg`).

### Engine Mounts

The engine is carried on three mounts: two encapsulated rubber mounts at the front left and right of the block and one rear mount on the transmission crossmember. On the Eldorado, the front mounts sit on special brackets welded to the frame; the rear crossmember carries the transmission mount (`bilder/motor/12_GM_500_V8_Motorlager_Eldorado_ShopManual.jpg`).

## 5. Powertrain: THM 425 and Front-Wheel Drive

The heart of the Eldorado is the “Unitized Power Package”: the engine sits longitudinally in front, directly followed by the Turbo Hydra-Matic 425 transaxle (1976 model AJ for carbureted, AK for EFI). It is a 3-speed automatic transmission developed from the THM 400, but it redirects power through a chain drive to an axle with differential located beneath the engine.

Power flow:

1. Engine → torque converter with stator (the 1976 version has no converter lock-up clutch).
2. Turbine → turbine shaft → drive sprocket → chain → driven sprocket on the offset input shaft (Shop Manual, p. 7-69, Fig. 7-115).
3. Input shaft → Simpson planetary gearset with clutches, bands, and freewheels (3 gears) → output flange to the final drive.
4. Spiral bevel ring-and-pinion set with **2.73 : 1** → bevel gear differential.
5. Side gears → output shafts (right side longer, with support bearing) → inner tripot constant-velocity joints → half shafts → outer ball-type constant-velocity joints → front wheels. The right half shaft carries a torsional damper against vibration.

Ratios: 1st gear 2.48 : 1, 2nd gear 1.48 : 1, 3rd gear 1.00 : 1; final drive 2.73 : 1. This gives overall ratios of 6.77 / 4.04 / 2.73. Reverse in the THM 400 family is about 2.0 : 1; the value was not separately verified in the 1976 manual excerpt.

Why this layout? The longitudinally mounted V8 and the transaxle fit into the front of the car without pinching the passenger compartment; the heavy engine presses on the driven front wheels, which improves traction in wet and snow. The differential sits compactly under or beside the engine; the engine's oil pan lies next to it. In photos `bilder/fahrwerk/01`, `02`, and `12`, the blue oil pan can be seen next to the transmission case. The clip `videos/08_frontantrieb_differential_im_motorraum.mp4` shows what the differential area looks like in the engine bay of a GM front-wheel-drive car with the same transaxle concept.

Drawings: `bilder/motor/13_GM_THM425_Transaxle_Schnitt_ShopManual.jpg` (sectional view with converter, planetary gearset, chain, differential), `14_GM_THM425_Kupplungspakete_Kennwerte_ShopManual.jpg`, `15_GM_THM425_Schaltmatrix_ShopManual.jpg`, `bilder/fahrwerk/13_Antriebswellen_CV_Gelenke_Explosionszeichnung_ShopManual.jpg`.

## 6. Front Suspension, Steering, and Brakes

### Front Suspension

The front suspension is independent with upper and lower control arms (double wishbone, unequal length), ball joints outboard, and rubber bushings inboard. Instead of coil springs, two **torsion bar springs** sit longitudinally in the frame: at the front they act on the lower control arms, at the rear in an adjustable arm in the torsion bar crossmember. The adjusting bolt sets vehicle height (standing height), not spring rate. An anti-roll bar connects the lower control arms; the telescopic shock absorbers sit between control arm and frame rail. The upper control arms have eccentric bolts for camber and caster.

Alignment specifications per Shop Manual (Fig. 3-41): left camber 0° ± 3/8°, caster 0° ± 1/2°, toe 0 to 1/16 in (adjustment tolerance ± 1/16 in). The small caster specification and the soft setup explain the light steering with little feedback. Drawing: `bilder/fahrwerk/10_Vorderachse_Eldorado_Explosionszeichnung_ShopManual.jpg`; alignment table `11_Vorderachse_Eldorado_Spureinstellwerte_ShopManual.jpg`; ride heights `12_Standhoehe_Eldorado_ShopManual.jpg`.

### Steering

Power steering with recirculating-ball steering (Saginaw) and variable ratio: **20.0 : 1 on center, 16.0 : 1 at full lock** (Eldorado; other Cadillacs 16/13). The steering gear sits on the left frame rail. The linkage consists of the pitman arm, idler arm, forged drag link, two tie rods with adjusting sleeves, and a steering damper between drag link and frame. The vane pump sits at the front left of the engine and supplies, besides the steering, the Hydro-Boost brake booster. Drawings: `bilder/fahrwerk/24_Servolenkung_Getriebe_Pumpe_Schnitt_ShopManual.jpg`, `25_Steuerung_Laengslenker_Eldorado_ShopManual.jpg`.

### Brakes

For 1976, the Eldorado has **four disc brakes** with single-piston floating calipers and 11-inch diameter discs. At the front, the disc is mounted “floating” on the hub (separate hub and disc, held by the lug nuts); at the rear, a mechanical parking brake with automatic adjustment sits in the caliper (threaded spindle with cone and clutch). There is no metering valve any more; the combination valve block contains only the proportioning valve and the pressure differential switch.

Instead of a vacuum brake booster, a **Hydro-Boost** system is used: the power steering pump supplies hydraulic pressure to a brake booster with accumulator, which transmits pedal pressure through a piston to the master cylinder. The Hydro-Boost has a pressure accumulator for emergency braking with the engine stopped; the exact number of brake applications is not given in the manual pages examined. The foot-operated parking brake acts mechanically on the rear calipers and, according to the manual, releases automatically by vacuum as soon as the selector lever is moved out of P or N.

Drawings: `bilder/fahrwerk/18_Scheibenbremse_vorn_Sattel_Schnitt_ShopManual.jpg`, `19_Scheibenbremse_hinten_Eldorado_ShopManual.jpg`, `20_Scheibenbremse_hinten_Sattel_Schnitt_ShopManual.jpg`, `21_Feststellbremse_hinten_Seilzuege_ShopManual.jpg`, `22_Hydroboost_Bremskraftverstaerker_System_ShopManual.jpg`, `23_Bremsen_Eldorado_Spezifikationen_ShopManual.jpg`. Photos of the installed brakes: `bilder/fahrwerk/07…11`.

## 7. Rear Axle and Automatic Level Control

The rear axle is a non-driven live axle (tubular axle without differential). It is located by **two upper and two lower trailing arms** (four-link) to frame and crossmember, supported by **coil springs**, and supplemented by an anti-roll bar. The shock absorbers are air-assisted “Superlift” dampers. The trailing arm bolts must only be tightened at normal ride height (vehicle on its wheels), because otherwise the rubber bushings are preloaded and the suspension becomes harsh.

**Automatic Level Control (ALC)** is standard on the Eldorado. It works purely pneumatically and mechanically, without electronics:

- A compressor operated by vacuum (intake manifold) and atmospheric pressure from the air cleaner fills a pressure reservoir to 100–140 psi.
- A height control valve sits on the frame crossmember above the right upper trailing arm and is connected to the axle by a linkage.
- The right shock absorber has two connections (control valve and shock absorber), the left one has one; under load the valve admits air into the air bellows of the dampers, which raise the rear, and under unloading air escapes.
- The system compensates for up to about 500 lb (227 kg) of load on the rear axle; the response is delayed by 4–18 s so that the system does not constantly correct over short bumps.
- For ride height inspection, the system must be bled; correct system pressure is 100–140 psi.

Drawings: `bilder/fahrwerk/14_Hinterachse_Eldorado_Explosionszeichnung_ShopManual.jpg`, `15_Niveauregeling_Komponenten_ShopManual.jpg`, `16_Niveauregeling_Kompressor_Behaelter_ShopManual.jpg`, `17_Niveauregeling_Hoehenregelventil_ShopManual.jpg`. Photos: `bilder/fahrwerk/03…06` (exhaust, resonator, and rear axle from below).

## 8. Electrical System, Climate Control, Comfort

The electrical system is 12 V, negative ground. The standard Delco alternator delivers 63 A, 80 A with the trailer towing package; ignition is a maintenance-free HEI system. For the simulation, a 12 V battery with typical cold-cranking capacity is sufficient. Other electrical systems:

- **Twilight Sentinel**: light-dependent automatic headlamp control with a photocell on the dashboard and a delay relay.
- **Automatic Climate Control**: fully automatic air conditioning with temperature selection, blower speeds, and air distribution; vacuum actuators for the air doors.
- **Cruise Control**: speed-regulating cruise control with vacuum actuation and brake lamp switch disengagement.
- **Seats**: driver's seat six-way power adjustable, passenger's seat optionally power; power windows and power door locks are standard equipment.
- **Radio**: AM/FM stereo with seek, in the photo with piano keys and tuning scale.
- **Seat belts**: front and rear belts, with a warning label on the sun visor (photo `bilder/interieur/29_sonnenblende_warnetikett.jpg`). Optional was the **ACRS** (Air Cushion Restraint System) with driver and passenger airbags; 1976 was the last year for this option, and it is rare on surviving cars.

## 9. Interior

The interior is designed for six people: two “Dual Comfort” individual seats in front that together act like a split bench (50/50 split bench with fold-down center armrests), and a full-width bench in the rear with a fold-down armrest. 1976 upholstery materials: Sierra-grain leather in eleven colors plus fabric/velour variants (Mansion Knit, Lush Velour, and others); the photos in the folder show light leather interiors in ivory, white, and brown, as well as a blue dashboard with white leather.

The dashboard is styled horizontally and fitted across its full width with wood appliqué. Behind the three-spoke steering wheel with wood appliqué on the rim and Cadillac crest in the hub sits a rectangular instrument cluster with speedometer (0–100 mph, scale in 10-mph steps), odometer, and fuel gauge (marked “UNLEADED FUEL ONLY”). The exact arrangement of the small gauges and warning lamps is shown in `bilder/interieur/03_instrumente_und_mitte.jpg` and `37_tacho_nah_ted7.jpg`; in the right section of the cluster sit warning lamps and the gear indicator. To the right follow radio, clock, and the automatic climate control panel; below them are ashtray and storage compartment.

The standard car has no center console; the automatic selector lever is on the steering column, and the parking brake is a foot pedal on the left. Power window switches and door lock switches are housed in the door trim panels; the panels have a wood strip at the top with door handle and window switches, and leather or carpet below. The rear seat back sits ahead of the top well, and the center armrest folds down.

The trunk is 13.6 cu ft; with the top open, the top well occupies the front. Photos `bilder/interieur/22_kofferraum_geoeffnet.jpg` and `23_kofferraum_detail.jpg` show the open trunk with a large round cover in the top well and the tool and jack equipment. For the 3D model, the shape of the top well and the position of the tank underneath are especially important.

## 10. System Sequence in Driving Operation

1. **Starting**: The ignition key (square head, for the ignition lock only) operates the starter; the HEI system ignites the mixture prepared by the Quadrajet. The carbureted version has a mechanical fuel pump on the engine, the EFI version an electric pump in the tank.
2. **Idle and Pulling Away**: The engine runs at 600 rpm in “Drive”. When pulling away, the converter multiplies torque. The chain transfers it from the turbine shaft to the transmission input. Clutches and bands select the gears of the planetary gearset. From the final drive, torque reaches the front wheels through differential and half shafts.
3. **Driving**: The high torque at 2,000 rpm keeps engine speed low; the automatic shifts early and smoothly. The soft torsion bars up front and coil springs at the rear absorb irregularities; automatic level control keeps the rear level under load. The steering operates at 20 : 1 around center and conveys little road feel.
4. **Braking**: The pedal actuates the Hydro-Boost, which applies hydraulic pressure from the power steering pump and accumulator to the master cylinder; the four calipers brake all wheels. The rear calipers contain the mechanical parking brake.
5. **Load Changes and Corners**: The live axle stays in track, located by the trailing arms; the anti-roll bar limits roll. The heavily loaded front and the long-travel, soft suspension produce understeer and pronounced body motions, and the 78-series tires with their tall sidewalls reinforce the comfortable “floating” feel.

## 11. Typical Weak Points and Aging (for Realistic Reference / Damage Model)

- **Torsion bars**: Fatigue causes the front to sag; ride height can be corrected with the adjusting bolt, but not spring rate.
- **Front suspension**: Ball joints, half shaft boots (tripot inner, ball outer), and knuckle bearings are wear items; the right half shaft with damper is more expensive.
- **Rear axle**: Trailing arm rubber bushings become brittle; tightening them at full droop makes the suspension harsh. The air bellows of the Superlift dampers develop leaks, and the compressor or height control valve can fail.
- **Brakes**: Hydro-Boost and power steering pump share the hydraulics; leaks or air in the system lead to weak brake assist. The rear calipers with integrated parking brake tend to have sticking adjusters.
- **Engine**: Oil consumption and leaks at valve covers, oil pan, and crankshaft seal; the timing chain is robust, ignition (HEI) and carburetor are low-maintenance, and the electric choke can stick. Cooling: radiator and water pump are thermally stressed by 2.3 t and large displacement.
- **Body**: Rust on frame rails, rocker panels, wheel arches, trunk floor, and in the top well; the top mechanism needs properly adjusted cables and lubricated joints.
- **Electrical**: Old connectors and ground straps, window motors, vacuum lines of the automatic climate control and cruise control.

## 12. What Matters for the Simulation

The following systems and values are directly relevant for BeamNG; the concrete implementation is in document 3:

- Engine: displacement, idle speed, torque curve around 2,000 rpm, peak power at 3,600 rpm, redline approx. 4,600 rpm (estimated), naturally aspirated engine, 3-speed automatic with torque converter.
- Drivetrain: front-wheel drive, longitudinally mounted engine, open differential, overall ratios 6.77 / 4.04 / 2.73, 2,350 kg mass with strong front bias.
- Chassis: soft torsion bar suspension at the front, four-link live axle with coil springs at the rear, automatic level control, anti-roll bars, telescopic dampers with low damping, 15-inch wheels with LR78-15 tires.
- Steering: variable ratio 20 : 1 around center, 16 : 1 at full lock; power assistance; no ABS.
- Brakes: four discs, Hydro-Boost, front/rear brake force split via proportioning valve; parking brake at the rear.
- Aerodynamics: large frontal area, high drag, sensitivity to crosswinds.
- Convertible top: mass and center-of-gravity shift with top open/closed (estimate: approx. 60–80 kg mechanism plus fabric, center of gravity low behind the rear seat), no influence on the suspension apart from weight distribution.

The corresponding figures, sources, and estimates are in `02-driving-characteristics-and-simulation.md` and `03-3d-model-and-beamng-implementation.md`.
