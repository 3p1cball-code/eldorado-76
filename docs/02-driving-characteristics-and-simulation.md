# 1976 Cadillac Eldorado — Driving Characteristics and Basics for the Simulation

This document translates the engineering from document 1 into driving behavior and into the figures needed for BeamNG. It distinguishes strictly between **documented** (factory manual, brochure, period tests, databases) and **estimated** (derived from physics or made plausible from photos/experience). Estimates are marked with “approx.”, “estimated”, or “assumption” and must not be treated as measured values.

## 1. Short Summary of the Driving Feel

The Eldorado is not a sports car but a 2.35-tonne front-wheel-drive car with 488 Nm of torque at 2,000 rpm, very soft long-travel suspension, and extremely indirect steering. Straight-line driving is calm; the steering is light and heavily filtered. In corners the car pushes over the front wheels (understeer), leans heavily to the side, the 78-series whitewall tires squeal early, and changes of direction take time. Accelerating from a stoplight gives strong pull thanks to front-wheel traction and the high engine weight, in the wet even more than in a rear-drive Cadillac of those years. Under hard braking the front dips markedly; the four disc brakes with Hydro-Boost bite strongly when cold but fade under sustained load. Automatic level control keeps the rear level under load without making the suspension stiffer.

## 2. Mass, Center of Gravity, Inertia

| Quantity | Value | Status / Source |
|---|---|---|
| Curb mass, convertible | 2,300–2,380 kg | databases vary (conceptcarz 2,304 kg, automobile-catalog 2,375 kg, carfolio 2,349 kg) |
| Curb mass, coupé | 2,190–2,300 kg | carfolio 2,190 kg; other sources uncertain |
| Mass for simulation (convertible, full tank, driver) | approx. 2,400–2,450 kg | assumption based on the range above |
| Weight distribution front/rear | approx. 58 : 42 (range 57 : 43 to 60 : 40) | **estimate**, not found in the sources; measure on scales |
| Center-of-gravity height | approx. 0.55–0.60 m | **estimate** (frame, heavy cast-iron engine mounted low, tall body) |
| Yaw moment of inertia about the vertical axis | approx. 5,800–6,500 kg·m² | **estimate** from mass and wheelbase (point-mass model approx. 5,900 kg·m²) |
| Frontal area A | approx. 2.3–2.4 m² | **estimate** from width × height × shape factor (2.027 × 1.374 × 0.85 = 2.37 m²) |
| Drag coefficient c_w | approx. 0.50–0.55 | **estimate** for the boxy shape with chrome bumpers and open top; closed rather 0.50, open 0.55 |
| c_w·A | approx. 1.15–1.30 m² | **estimate**; top speed follows from this (see Section 7) |

Weight distribution is the most important uncertain input. A 500 V8 with cast-iron block and heads weighs, with accessories, about 600–650 lb (270–295 kg, **estimate**, according to common experience; manufacturer figures for the bare engine are not in the folder), plus the THM 425 transaxle (dry approx. 90–100 kg, **estimate**), radiator, A/C, steering, and front suspension. The rear carries the live axle, springs, 104-l tank, and the convertible top. A 58 : 42 distribution is therefore plausible, as is 60 : 40 with heavy front-end equipment (A/C, Hydro-Boost). Before fine-tuning in BeamNG, be sure to weigh the car (front and rear axle separately, with half a tank and driver).

## 3. Suspension and Body Motion

### Documented Layout

- Front: double wishbone with **torsion bar springs**, telescopic shock absorbers, anti-roll bar. The torsion bar springs are soft and long-travel; ride height is set by an adjusting bolt at the rear torsion bar arm.
- Rear: live axle on four trailing arms, **coil springs**, anti-roll bar, air-assisted Superlift shock absorbers with Automatic Level Control.
- Final drive: none at the rear; unsprung mass at the rear consists of tubular axle, brakes, wheels, springs, and dampers and is therefore quite high (estimated 180–220 kg).
- Tires: LR78-15 radial with tall sidewall (78 series), also whitewalls. The tall sidewall acts as an additional springing element with low inherent damping.

### Derived Suspension Parameters (Estimate)

With a target natural frequency of 1.15 Hz front and 1.10 Hz rear, a total mass of 2,350 kg, and 58 % front load, the following results for the independent suspension:

| Quantity | Front | Rear |
|---|---|---|
| Axle load (at 58 : 42) | 1,363 kg | 987 kg |
| Mass per wheel | 681.5 kg | 493.5 kg |
| Wheel rate at 1.15 Hz front / 1.10 Hz rear | approx. 35.6 N/mm (203 lb/in) | approx. 23.6 N/mm (135 lb/in) |
| Spring rate at the spring, estimated motion ratio 1.0 front / 0.65 rear | torsion bar ≈ wheel rate (35.6 N/mm) | coil spring ≈ 23.6 / 0.65² ≈ 56 N/mm |
| Damping rate at the wheel at damping ratio ζ = 0.25–0.35 | approx. 2,460–3,450 N·s/m | approx. 1,700–2,390 N·s/m |
| Damping rate at the damper (motion ratio 1.0 front / 0.65 rear) | approx. 2,500–3,450 N·s/m | approx. 4,000–5,650 N·s/m |

These values are **starting values**, not factory specifications. A typical American luxury car of the 1970s has natural frequencies around 1.0–1.2 Hz and damping ratios around 0.25–0.35; the actual torsion bar and spring rates of the Eldorado are not in the available manual excerpt and would have to be measured on a vehicle (torsion bar: twist angle at known wheel load; coil spring: spring rate on a press).

### How This Feels and What Follows for BeamNG

- **Compression**: soft, long-travel, with after-oscillation following bumps (low damping ratio). In BeamNG, the dampers should not be too firm in rebound or compression, or the typical “floating” feel disappears.
- **Roll**: The high center of gravity and soft suspension produce clearly visible body lean in corners. Anti-roll bars are fitted front and rear, but their exact diameters are not in the sources. For the simulation, set a moderate roll stiffness that promotes understeer (front somewhat stiffer than rear, or balanced), and keep the roll motion visible.
- **Pitch**: Under braking the front dips deeply because the soft torsion bars have little anti-dive geometry. Under acceleration the rear squats slightly but is limited by the air dampers and the fairly stiff trailing arm location.
- **Live axle**: The rear axle stays in track over bumps but can shift slightly during quick load changes and mid-corner bumps; the rear feels less precise than an independent suspension. In the JBeam model, represent the axle as a rigid assembly with trailing arms and Panhard/anti-roll bar location, not as an independent suspension.
- **Automatic level control**: Under load the system raises the rear after 4–18 s until ride height is correct again; spring rate remains unchanged. In BeamNG this can be represented either with a slow-acting level controller (helper spring/shock absorber with variable preload) or not at all at first. More important than the control is the correct ride height loaded/unloaded.

## 4. Steering and Handling

### Documented Layout

- Power steering with variable ratio: **20.0 : 1 on center, 16.0 : 1 at full lock**.
- Pitman arm, idler arm, one-piece drag link, two tie rods, steering damper on the drag link.
- No level control of the steering, no active steering, no four-wheel drive.

### Derived Behavior

- **Center**: 20 : 1 is very indirect for a passenger car. One turn of the steering wheel (360°) corresponds to only 18° of wheel rotation, a little more near full lock. Together with the strong power assistance and the steering damper, this gives light, vague, heavily filtered steering with little feedback. In BeamNG, do not set the steering ratio to a sporty 13–15 : 1, but model it around 20 : 1 (the variable ratio can be approximated with a slightly more progressive curve).
- **Maneuverability**: With a 3.21 m wheelbase and 2.03 m width, the car is unwieldy. Turning circle is estimated at 12.5–13.5 m curb to curb (not found in the sources; calculated from wheelbase and an estimated inner wheel angle of approx. 33–36°).
- **Lock-to-lock**: estimated 3.2–3.6 steering wheel turns (from 16 : 1 ratio at full lock and estimated wheel angle; not a factory figure).
- **Understeer**: The combination of front-mounted engine, front-biased weight distribution, soft front suspension, 78-series tires, and open differential produces clear understeer on turn-in. The limit announces itself through early tire squeal and pushing over the front wheels. Lifting off the throttle stabilizes the rear; applying throttle increases understeer (with front-wheel drive).
- **Load change**: Abruptly lifting off mid-corner can slightly unload the rear as weight shifts forward; because of the live axle and soft bushings, the rear responds more sluggishly than with a modern twist-beam axle. No ESP, no ABS, no traction control.
- **Torque steer**: The THM 425 layout with longitudinally mounted engine and chain offset is considered largely free of torque reaction in the steering by design; period reports emphasize that the effect is hardly noticeable in normal driving. Under full throttle from a standstill with 488 Nm and an open differential, the inner front wheel is more likely to spin than the car to pull hard to one side. In BeamNG, torque steer can easily be provoked through different half shaft angles and friction values; for the stock condition it should remain low.
- **Straight-line stability**: With correct caster (0°) and play in the steering, straight-line running is stable but not eager to self-center. The car does not like tramlines and longitudinal joints with its wide, tall tires.

## 5. Powertrain and Traction

- **Power**: 142 kW (190 hp) at 3,600 rpm, **488 Nm at 2,000 rpm** (carbureted). The EFI version has 160 kW and 542 Nm. The power curve is heavily tuned for low engine speeds; torque falls off markedly above 4,000 rpm.
- **Transmission**: 3-speed automatic with torque converter, ratios 2.48 / 1.48 / 1.00, final drive 2.73 : 1. At 2,000 rpm, theoretical speeds are 40.6 km/h in 1st, 68.1 km/h in 2nd, and 100.8 km/h in 3rd (with tire radius 0.365 m). At 3,600 rpm, 3rd gear gives 181.5 km/h, which limits top speed.
- **Performance** (period figures, varying): 0–60 mph (0–96.6 km/h) in **10.9 s** in Motor Trend's test (July 1975) of a 1975 coupé with 190 hp, cited at Ate Up With Motor (“Last Time Around: The 1971–1976 Cadillac Eldorado Convertible”). NotoriousLuxury gives for the 1976 model with 215 hp and 542 Nm, i.e. the fuel-injected version, 11.4 s, 0–100 mph 37.8 s, ¼ mile 18.4 s at 78 mph, and 115 mph top speed. For the 1975 coupé with 190 hp, the same site gives 12.9 s, 42.9 s, and 19.5 s at 75 mph, without a test source. automobile-catalog estimates 12.8 s and 41.6 s for the 1975 coupé. Other sources cite 15.1 s, which seems too slow and probably stems from a different test setup. Review status: 20.12.2026. For BeamNG: 0–100 km/h in **approx. 11.5–12.5 s**, 0–160 km/h in approx. 35–40 s, top speed **approx. 175–185 km/h**.
- **Fuel consumption**: 10.8 mpg US (21.8 l/100 km) as combined database value (automobile-catalog), Fuelly average 9.1 mpg (25.8 l/100 km) from real user data, on the highway approx. 14–16 mpg (15–17 l/100 km). For BeamNG, fuel consumption is secondary, but a 104-l tank and high consumption determine range (realistically 350–450 km).
- **Traction**: The high front weight share (approx. 58 %) improves traction at the drive axle, especially on wet or snow-covered roads. At the same time, weight shifts rearward under acceleration, unloading the front axle. With an open differential (no limited-slip differential standard) and 488 Nm, the inner front wheel can easily spin under full throttle, especially on wet roads and with a loaded rear (automatic level control raises only the rear, not the front axle load). In BeamNG, use an open differential (torqueBias near 1.0 or standard differential) and realistic tire friction.

## 6. Brakes

- **Documented**: four-wheel disc brakes, disc diameter 11 inches (approx. 279 mm), single-piston floating calipers, Hydro-Boost with accumulator, proportioning valve, no ABS (Track Master dropped in 1976).
- **Behavior**: Cold and dry, the car decelerates strongly and with good modulation because the Hydro-Boost delivers pressure immediately. The 2.3 t mass and the small 11-inch discs lead to fade under repeated hard braking (mountain road, trailer towing, stoplight stops from high speed). With the engine stopped, power assist drops off after a few pedal applications because the accumulator depletes; after that only limited mechanical residual braking remains. For the simulation it is sufficient that brake force drops with overheating and there is no ABS.
- **Deceleration (estimate)**: Cold 0.85–0.90 g, giving about **45–47 m** from 100 km/h without reaction time; hot 0.65–0.70 g, or 58–61 m. Time from 100 to 0 km/h approx. 3.2–3.5 s.
- **Brake balance (estimate)**: Approx. 65–70 % of braking force at the front, 30–35 % at the rear. The proportioning valve prevents overbraking of the light but load-dependent rear axle.

## 7. Aerodynamics and Top Speed

At c_w ≈ 0.52 and A ≈ 2.37 m² (c_w·A ≈ 1.23 m²), the car needs about 94 kW at 180 km/h for aerodynamic drag alone, plus approx. 12–15 kW rolling resistance. With 142 kW engine output and approx. 75–80 % drivetrain efficiency (converter, automatic, final drive, tires), about 106–113 kW remain at the wheels, making 180 km/h just achievable. At 190 km/h the requirement rises to approx. 111 kW aerodynamic drag plus rolling resistance, thus over 125 kW, which is no longer covered. This fits well with the period figures of **109–115 mph (175–185 km/h)**. The engine speed limit in 3rd gear (3,600 rpm at 181 km/h, above which power falls off) confirms the figure.

The large frontal area, tall tire sidewalls, soft suspension, and absence of aerodynamic aids make the car noticeably sensitive in strong crosswinds and on bridges. In BeamNG, model this through a large frontal area and c_w around 0.52, not through unrealistically high downforce or pressure.

## 8. Reference Values for the Simulation (with Status)

| Parameter | Recommended Value / Range | Status |
|---|---|---|
| Curb mass | 2,350 kg (convertible fully fueled, without driver) | database average; reweigh |
| Mass with driver | 2,430 kg | assumption |
| Weight distribution | 58 : 42 (front : rear) | estimate, measure |
| Center-of-gravity height | 0.57 m | estimate |
| Wheelbase / track | 3.208 / 1.618 / 1.615 m | documented |
| Tire radius | 0.365 m (LR78-15, Ø approx. 0.73 m) | estimated from tire size |
| Natural frequency front / rear | 1.15 / 1.10 Hz | estimate (target value) |
| Damping ratio | 0.25–0.35 | estimate |
| Anti-roll bar front / rear | moderate, front somewhat stiffer | estimate |
| Steering ratio | 20 : 1 center, 16 : 1 full lock | documented |
| Steering wheel turns lock-to-lock | 3.2–3.6 | estimate |
| Top speed | 180 km/h | period figures + plausibility check |
| 0–100 km/h | 11.5–12.5 s | period figures (10.9–11.4 s to 60 mph) |
| ¼ mile | 18.0–18.8 s | period figure 18.4 s at 78 mph |
| Deceleration cold / hot | 0.85–0.90 g / 0.65–0.70 g | estimate |
| c_w / A | 0.52 / 2.37 m² | estimate |
| Fuel tank capacity | 104 l | documented |
| Combined fuel consumption | 21–22 l/100 km (database), real 18–26 l/100 km | database/experience |

## 9. Tuning Starting Point for BeamNG

The following values are a **starting point** for matching the handling and not factory data. Units and nomenclature follow common JBeam conventions; the final conversion to spring/damper positions depends on the chosen kinematics.

1. **Mass and center of gravity**: total mass 2,350 kg, of which 58 % on the front axle. Choose the longitudinal center-of-gravity position so that axle loads match 58/42 (42 % of the wheelbase ahead of the rear axle, i.e. approx. 1.35 m behind the front axle). Height approx. 0.57 m. Set yaw inertia through mass distribution (engine/transmission front, body, rear axle), target approx. 6,000 kg·m².
2. **Suspension**: wheel rates front approx. 35 N/mm, rear approx. 24 N/mm. With a JBeam spring at motion ratio 1.0, apply directly; with a leveraged arrangement, divide the rate by the square of the motion ratio. Generous travel (approx. 120–150 mm compression front, 110–140 mm rear) so the car does not bottom out. Keep progressive bump stops soft.
3. **Dampers**: damping ratio 0.25–0.35; rebound about 1.2 to 1.5 times as strong as compression, as with classic twin-tube dampers. No sporty firm dampers, or the character is lost.
4. **Anti-roll bars**: Moderate at the front, somewhat softer at the rear; the goal is light understeer and visible roll. Set the exact balance through roll stiffness distribution (front approx. 55–60 % of total roll stiffness).
5. **Tires**: friction coefficient dry approx. 0.85–0.95 (old radial tires with comfort compound), wet 0.55–0.65; model high sidewall compliance through low lateral stiffness and compliance. Tire diameter 0.73 m, section width 0.244 m, static radius approx. 0.323 m (reference tire see `modell/README.md`). The tread is narrower than the section width.
6. **Steering**: ratio around 20 : 1, high power assist, maximum wheel angle approx. 33–36°, effective steering damper. Self-centering may be weak.
7. **Powertrain**: naturally aspirated engine with the torque curve from document 3, torque converter automatic with soft, early upshifts (part load 1→2 at approx. 15 mph / 24 km/h, 2→3 at approx. 30 mph / 48 km/h per Cadillac manual for the THM 400 series; full load 1→2 at approx. 44–48 mph / 71–77 km/h, 2→3 at 77–83 mph / 124–134 km/h). Open differential, overall ratio 2.73 in 3rd gear.
8. **Brakes**: brake torque front approx. 3,500 Nm and rear approx. 1,800 Nm per wheel as a starting value (well above the grip-limited requirement of approx. 2,650 and 1,150 Nm respectively, so that the tires rather than the brakes are the limit). Brake balance approx. 65–70 % front. Model fade through a temperature factor or at least through manually reduced brake force after sustained load; ABS and ESP stay off.
9. **Aerodynamics**: c_w·A ≈ 1.23 m², center of drag near vehicle center, slight lift at the front (estimated, from the wedge shape) or neutral. No downforce.
10. **Automatic level control**: Either omit or model as a slow level control (time constant 4–18 s) with limited travel. For the first iteration, correct ride height is enough; the control is fine-tuning work.

## 10. What Is Documented and What Is Not

**Documented by manual, brochure, or period sources:** dimensions, wheelbase, tracks, engine power and torque, bore/stroke/compression ratio/firing order, transmission ratios (2.48/1.48/1.00), final drive 2.73, front and rear suspension concept, steering ratio 20/16, brake concept (4 discs, 11 inches, Hydro-Boost), fuel tank capacity, fluid capacities, tire size LR78-15, rim size 15 × 6 JK, automatic level control function, convertible top mechanism, production figures, 0–60 figures (period tests), top speed (period figures), fuel consumption (database/period figures).

**Not documented, only estimated or derived:** weight distribution, center-of-gravity height, yaw inertia, spring rates, damper curves, anti-roll bar stiffness, suspension geometry and pickup points, tire friction values, brake balance, braking deceleration, stopping distances, turning circle, steering wheel turns, c_w and frontal area, exact power/torque curve over the full engine speed range, reverse gear ratio, transmission shift schedules, engine and transmission masses, suspension travel.

Only the following helps for reliable simulation values of the estimated quantities: weigh the vehicle (axle loads with half a tank), measure spring rates, measure steering angle and turning circle, and if necessary take acceleration and braking measurements with GPS/phone app. The images and drawings in the folder provide the geometry for this.
