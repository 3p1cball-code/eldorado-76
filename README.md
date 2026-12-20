# 1976 Cadillac Fleetwood Eldorado

A 3D model of the 1976 Eldorado Convertible and a drivable BeamNG.drive mod
built from it: a 991-node, 6,152-beam soft body with the 500 V8, the THM 425
transaxle, torsion-bar front suspension, live rear axle, a folding convertible
top and a tested damage model. The car was modelled in 3ds Max from 2008 and
appeared in the 2012 **King of the Hill** animation project; the final model is
the author's own remodel in Blender 5.3 from December 2026, built with AI
support (opencode). All renders and the mod are made from that remodel.

![1976 Cadillac Eldorado at golden hour](renders/01-golden-hour-front.png)

*Blender 5.3, Cycles. Dunbarton Green, black dashboard and carpet, light beige
leather, black soft top.*

## The car

| | 1976 Cadillac Fleetwood Eldorado L67 Convertible |
|---|---|
| Built | 14,000 convertibles (35,184 coupés, 49,184 cars in total); last model year of the 500 V8 and of the factory convertible |
| Engine | Cadillac 500 V8, 8,194 cm³, OHV, 8.5 : 1, 190 hp (142 kW) at 3,600 rpm, 488 Nm at 2,000 rpm |
| Drivetrain | Front engine, front-wheel drive; THM 425 three-speed automatic transaxle, final drive 2.73 : 1 |
| Front suspension | Double wishbone, torsion bar springs, shock absorbers, anti-roll bar |
| Rear axle | Live axle on four trailing arms, coil springs, anti-roll bar, automatic level control |
| Brakes | Four-wheel discs, Hydro-Boost |
| Dimensions | 5,692 x 2,027 x 1,374 mm; wheelbase 3,208 mm; track 1,618 / 1,615 mm |
| Weight | about 2,300 to 2,380 kg (sources vary) |

The two research documents in [`docs`](docs) collect the factory data and what
follows from it for a simulation: [how the car works](docs/01-technology-and-how-it-works.md)
and [driving characteristics and simulation values](docs/02-driving-characteristics-and-simulation.md).
The sources, with what each one was used for, are listed in
[docs/sources.md](docs/sources.md).

## The BeamNG mod

The mod turns the exported mesh into a BeamNG.drive vehicle without a single
rigid body: 991 nodes, 6,152 beams, 234 deformable meshes, 2,301 kg dry.

What is in the vehicle:

- Body, frame, front and rear suspension modelled as beams with their own
  stiffness, damping, bump stops and droop limits. The body deforms plastically
  under load; glass, lamp lenses and panels have their own damage groups.
- Drivetrain from the factory layout: 500 V8 with torque curve and THM 425
  three-speed transaxle driving the front wheels, open differential, front disc
  brakes with the rear discs on a live axle.
- Folding convertible top as a kinematic animation (Alt+V, 8 s, the side windows
  follow), driver and passenger door (Alt+F, Alt+B), parade boot that replaces
  the folded cloth at the end stop.
- Moving speedometer needle driven by wheel speed, oil and water temperature,
  brake and smoke state, working lights and turn signals, license plates
  front and rear.
- 20 factory paints and 11 interior trim codes, plus the free combination
  "Paint 2 = leather, Paint 3 = dash and carpet" used for the green car shown
  here (Dunbarton Green, Leather - Antique Light Buckskin, Trim - Black).

Measured in the headless console client (BeamNG.drive 0.41, 2 kHz), all from
the last test series:

| Test | Result |
|---|---|
| Acceleration, 0 to 100 km/h | 12.0 s; quarter mile 18.3 s at 77 mph (124 km/h) |
| Top speed | 181.0 km/h |
| Full brake application in the elastic test | peak 0.83 g; the inner front knuckle point moves 80.2 mm and the inner rear one 100.2 mm relative to the frame centre |
| Steady cornering radius at 10 / 35 / 65 / 95 km/h | 11.75 / 59.63 / 204.34 / 621.68 m, roll angle at 65 km/h 2.17° |
| Front axle over a 250 mm hill at 50 km/h | camber 8.1°, toe -1.6°, no broken beams |
| Full lock starts on 0, 15 and 25 % grades | max. 30.2° at 15 %, no flipped wheel, no broken beams |
| Ramp articulation | 43.5 % of the twist on the front axle |
| Ridge at 50 and 100 km/h, drops from 0.5, 1.0 and 1.6 m | nothing breaks; from 1.6 m 40 beams deform plastically, worst 11.2 mm (A-pillar) |
| Standard test cycle (probe) | 0 broken beams, 0 plastic deformation groups, worst 0.24 mm |

The development log, with causes, counter-tests and the numbers of every round,
is in [physik/README.md](physik/README.md).

### Install

Download `eld76_cadillac_v1.0.zip` from the Releases page of this repository
and unpack it into your BeamNG user folder under `mods/unpacked/` (or drag the
zip into the game's mod manager). The top level of
the archive is `vehicles/eld76_cadillac/`. The car then appears in the vehicle
selector as **Eldorado Convertible 1976**, configuration **L67 500 V8, THM 425**.

Tested with BeamNG.drive 0.41. The package contains only the vehicle; the test
rigs and reference cars of the development suite are not part of it.

## Renders

Four renders of the final model, 2560 x 1440, Cycles on the GPU. The scene is
built by [`renders/cine.py`](renders/cine.py) on top of `eld76_cadillac.blend`:
wet asphalt, physical sky, per-shot lamps and paint.

![Golden hour, front three-quarter](renders/01-golden-hour-front.png)
*Golden hour, front three-quarter, top open.*

![Grille and headlamp detail](renders/02-grille-detail.png)
*Grille, headlamp and hood ornament, shallow depth of field.*

![Cockpit](renders/03-cockpit-sunset.png)
*Cabin from the driver's side: black dashboard and carpet, light beige leather, wood trim.*

![Studio](renders/04-studio-dark.png)
*Dark studio, front three-quarter, top closed.*

## In the game

Screenshots taken in BeamNG.drive 0.41 with the mod installed. The capture mod
that places the car, sets time of day and camera and saves the frames is in
[`beamng/capture`](beamng/capture).

![Italy, top open, front three-quarter](beamng/beamng-italy-open-front.jpg)
*Italy, top open, late afternoon.*

![Italy, cockpit](beamng/beamng-italy-cockpit-open.jpg)
*Cockpit view, black dash and light beige leather.*

![Italy, low front view](beamng/beamng-italy-low-front.jpg)
*Low front view.*

![Italy, rear detail](beamng/beamng-italy-rear-detail.jpg)
*Rear detail with tail lamps and license plate.*

![Italy, side profile](beamng/beamng-italy-side-open.jpg)
*Side profile, top open.*

![Utah, top closed, front three-quarter](beamng/beamng-utah-closed-front.jpg)
*Utah, top closed, front three-quarter.*

![Utah, top closed, rear three-quarter](beamng/beamng-utah-closed-rear.jpg)
*Utah, rear three-quarter with the top closed.*

![Utah, cockpit, top closed](beamng/beamng-utah-cockpit-closed.jpg)
*Cockpit view with the top closed.*

More: [italy-open-rear](beamng/beamng-italy-open-rear.jpg),
[utah-closed-low](beamng/beamng-utah-closed-low.jpg).

## History

The 1976 Eldorado was modelled in 3ds Max between 2008 and 2012. The renders of
that time tell the story of the red convertible arriving at the house on the
hill; Alex called the project **King of the Hill** (xoio artists feature, 2012).
The animation sequences rendered in 2012, three Premiere test cuts and the first
animation tests from 2008 and 2010 are attached to the release. In 2015 and 2016
the model was reworked for Corona Renderer. The final model is the author's own
remodel in Blender 5.3 from December 2026, built with AI support (opencode); the
renders above and the BeamNG mod are made from it.

The complete timeline with all images is in [history/README.md](history/README.md).

![Studio panorama, two side views, July 2012](history/images/2012-07-studio-panorama.jpg)
*July 2012: studio panorama, 7680 x 1080, two side views of the finished 3ds Max model.*

![First studio render, September 2008](history/images/2008-09-red-render.jpg)
*September 2008: first studio render of the early model.*

![Front render, May 2009](history/images/2009-05-front-render.jpg)
*May 2009: front view of the model state `eldorado.max`.*

![King of the Hill still, February 2012](history/images/2012-02-still-driveway.jpg)
*February 2012: high-resolution still of the King of the Hill set.*

![King of the Hill animation, February 2012](history/images/2012-02-animation-driveway.jpg)
*February 2012: frame of the first animation sequence.*

![King of the Hill animation, May 2012](history/images/2012-05-animation-interior.jpg)
*May 2012: interior frame of the third animation sequence.*

![King of the Hill animation, July 2012](history/images/2012-07-animation-rear.jpg)
*July 2012: rear view with the top closed, fourth animation sequence.*

![Corona renderer test, November 2015](history/images/2015-11-corona-test.jpg)
*November 2015: test render of the front end during the Corona remodel.*

## Documentation

| File | Content |
|---|---|
| [docs/01-technology-and-how-it-works.md](docs/01-technology-and-how-it-works.md) | The 1976 Eldorado as built: body, top, 500 V8, THM 425, front and rear suspension, steering, brakes, electrical system, interior, weak points |
| [docs/02-driving-characteristics-and-simulation.md](docs/02-driving-characteristics-and-simulation.md) | Mass, centre of gravity, suspension, steering and powertrain behaviour, brakes, aerodynamics, reference values for the simulation, tuning starting point |
| [docs/03-3d-model-and-beamng-implementation.md](docs/03-3d-model-and-beamng-implementation.md) | What the references are worth for modelling; checklist for exterior, interior and chassis; JBeam data sheet, torque curve, shift points, spring and damper calculation |
| [docs/04-beamng-model-preparation-and-pipeline.md](docs/04-beamng-model-preparation-and-pipeline.md) | Coordinates, scale, flexbodies, props, naming, triangulation, materials, DAE export, mod folder, JBeam skeleton, test and acceptance checklist |
| [docs/sources.md](docs/sources.md) | Sources for the texts and data, with URLs and what each one was used for |
| [modell/README.md](modell/README.md) | The Blender master: collections, variants, cameras, how the model was fitted to the factory dimensions, export pipeline |
| [physik/README.md](physik/README.md) | The BeamNG mod: build and test commands, stiffness of the body, rounds 5 to 13, known limits |
| [history/README.md](history/README.md) | Project history 2008 to 2026 with early renders |

## Repository layout

| Folder | Content |
|---|---|
| `renders/` | Current Blender renders and `cine.py`, the script that produces them |
| `beamng/` | In-game screenshots and `capture/`, the Lua capture mod |
| `history/` | Timeline and selected renders from 2008 to 2016 |
| `docs/` | The four technical documents and the source list, in English |
| `modell/` | Blender-side tooling: `collada.py` (export), `check.py` (validation), mesh data (`parts.json`, `hardpoints.json`, ...), model notes |
| `physik/` | BeamNG mod source: `build.py` and its modules generate the JBeam, controller, materials and textures; `*.lua` test scripts, `run` and `spiel` commands, test configuration JSON |
| `atelier/` | Scripts that imported and reworked the original 3ds Max files on the way to the Blender master |
| `history/images/`, `renders/`, `beamng/` | Images shown in the READMEs |

The folders are kept as they are named in the working project so that the
scripts in `physik/` and `modell/` keep their relative paths. Notes on naming
are in the translated documents.

## Downloads (Releases)

| Asset | Content |
|---|---|
| `eld76_cadillac_v1.0.zip` | The BeamNG mod, ready to install (58 MB) |
| `eld76_cadillac.blend` | Blender 5.3 master scene |
| `eld76_bewegung.blend` | Movement study: steering sweep, suspension and folding top geometry |
| `eld76_wheel_15x6jk.blend`, `eld76_tire_lr78_15.blend` | Wheel and tyre parts |
| `eld76_model_master_export.zip` | Exported master model (DAE, textures, materials) for rebuilding the mod |
| `eldorado-max-milestones-2008-2011.zip` | 3ds Max milestones: `eldorado.max` 2009, `eldorado01_animation` 2009, `eldorado_01` 2010, `eldorado_10` 2010, `eldorado_20` 2010, `eldorado_30` 2010, `eldorado_40` 2011, `eldorado_44` 2011 |
| `eldorado-max-milestones-2012-2016.zip` | 3ds Max milestones 2012: `eldorado_47`, `eldorado_47_rigged`, `eldorado_4_roman` |
| `eldorado-corona-remodel-2015-2016.zip` | The Corona remodel: `eldorado_corona_70s.max` (2015, scene `corona70s`) and `eldorado_corona.max` (2016) |
| `king-of-the-hill-cuttest-2012-02-14.mp4`, `king-of-the-hill-cuttest-2012-05-11.mp4`, `king-of-the-hill-cuttest-2012-07-28.mp4` | King of the Hill animation: three Premiere test cuts (1280 x 720, 9.5, 15 and 21 s) |
| `animation-test-2008-11-04.avi`, `top-animation-test-2010-06-25.mp4` | First animation test (orbiting model, 2008) and folding-top animation test (2010) |

## Building from source

The Blender master is exported with `modell/collada.py` (see
[modell/README.md](modell/README.md)). `physik/build.py` reads the export and
writes the mod into `physik/testprofil/vehicles/eld76_cadillac/`:

```sh
cd physik
uv run --with numpy --with pillow python -I build.py --assets
```

It needs the exported model in `modell/vehicles/eld76_cadillac/` (from
`eld76_model_master_export.zip` or regenerated from the `.blend`),
`modell/parts.json` and `modell/hardpoints.json`. The test suite starts the
BeamNG console client on the workstation over SSH (`bash run`, `HILL=1 bash run`,
`LOCK=1 bash run`, ...); the commands and what each one checks are in
[physik/README.md](physik/README.md). The kinematic checks in `cockpit.py` run
without the game:

```sh
uv run --with numpy --with scipy --with pillow python cockpit.py
```

## What is not in this repository

The photo, video, brochure and manual references used while researching the car
are third-party material and stay in the author's private collection; only the
facts taken from them and the list of sources are published. The 90 GB archive
of the 2008 to 2016 project (render sequences, global illumination caches, scene
files) also stays on the archive drive. Everything shown here, the model
geometry, the textures, the renders and the code, was made by the author.

## License and credits

Code (scripts in `physik/`, `modell/`, `atelier/`, `renders/`, `beamng/capture/`)
is under the MIT License, see [LICENSE](LICENSE). The 3D model, textures,
renders, screenshots and documents are licensed under
[CC BY-NC-SA 4.0](https://creativecommons.org/licenses/by-nc-sa/4.0/).

Cadillac and Eldorado are trademarks of General Motors. This is a non-commercial
fan project and is not affiliated with or endorsed by General Motors.

Author: Alex Riedel (Alexander Riedel), 2008 to 2026.
