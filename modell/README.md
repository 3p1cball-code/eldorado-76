# Cadillac Fleetwood Eldorado Convertible L67, 1976 Model Year

`eld76_cadillac.blend` contains the convertible in the scene `Eldorado | Riedel 47 | UPP`. Body, interior, wheels and trim parts mostly come from Alex's `eldorado_47.max`, the steering wheel from `eldorado_44.max`. Both original files are stored under `cadillac eldorado 1976 II/Modelle/Eldorado`. The import does not deliver the complete modifier stack. The hood, top well cover and trunk lid therefore have new symmetry, smoothing and solidify modifiers. The side view is fitted to a photo of a 1976 convertible and to the factory dimensions (see Dimensional match).

Frame, rear axle, springs and dampers come from the first version in `../modell_v1/`. Engine block and cylinder heads do as well; they are reworked. Drivetrain, steering, front steering knuckles, brake rotors and calipers are rebuilt (see below). Mounting dimensions, attachment panels, the closed top and the rear fender skirts are approximations.

The previous state without the drivetrain and with the shaft at the front is in `../modell_47_vor_upp/`.

## In Blender

Under `Export` is the collection `vehicles/eld76_cadillac/eld76_cadillac.dae`. In the Outliner, the variants can be toggled via the monitor and camera icons for viewport and render:

- Open: `08 Open` on, `09 Closed` off.
- Closed: `08 Open` off, `09 Closed` on. The side windows belong to the closed state.
- Rear fender skirts: show or hide `10 Skirts` separately.
- Engine bay: hide `eld76_hood`, `eld76_hood_spear` and `eld76_emblem_hood`. The camera `V8` looks into the engine bay from the front.

`Orthos` contains `Links`, `Rechts`, `Top`, `Frontansicht` and `Heckansicht`. For the side views 1920 × 600 fits, for top view 1920 × 810. The perspective cameras, the studio floor and the lighting are in `Source/Studio`. `eld76_wheel_15x6jk.blend` and `eld76_tire_lr78_15.blend` contain the left wheel parts around the local origin.

## Dimensional Match

Basis are the factory dimensions (length 5,692, width 2,027, height 1,374, wheelbase 3,208, track 1,618/1,615 mm) and `bilder/exterieur/30_conv_schwarz_serie_seite_links.jpg`. The photo was taken almost orthographically; both tires appear the same size. It is scaled using the two wheel centers and the factory wheelbase. All heights are therefore relative to the wheel center (365 mm in the model), regardless of how much the tires compress.

The line blueprints in `bilder/blueprints/01…04` are only of limited use for this. They show round dual headlights at the front and fender skirts at the rear, so the front end of 1973/74. Door and windshield sit 100 to 150 mm further back than on all 1976 photos, and the ratio of wheelbase to length deviates by almost 3% from the factory dimensions. The heights of the continuous body (trim strip, front wheel arch, hood line), by contrast, agree with the photo to about 20 mm when the tire compression of a good 40 mm is taken into account.

I discarded the first fit over 195 point pairs. The thin-plate spline matched the photo points to within a few millimeters but pulled dents into the hood, door seams and wheel arches between the points. The previous statement of “at most 4 mm” described only the deviation at the control points.

The rebuild starts again from `../atelier/assembled.blend`. `datum.py` adjusts the height via broad transitions between front end, cabin and rear. `fit.py` and `motion.py` use the same height function. The center strip is created only on the finished hood. The rocker panel has a continuous profile so that the door gaps do not pull notches into the chrome.

`../atelier/soll_photo.py` reads the edges from photo 30. Hood line, top edge of the door, windshield frame and cornering lamp were read by hand. `fit_side.json` compares the shifted starting points with the photo values. These are approximations. The model still visibly deviates, especially at the hood nose and the windshield frame.

Z coordinates in the vehicle, wheel center at 365 mm:

| Feature | Model | Photo or target value |
|---|---:|---:|
| Front wheel arch, above the axle | 754 | 757 |
| Rear wheel arch, above the axle | 689 | approx. 685 |
| Trim strip front / rear | 699 / 667 | 699 / 667 |
| Top edge of door | 986–1,011 | 1,003 |
| Hood at the nose | approx. 969 | 930 |
| Hood ahead of the windshield | approx. 1,053 | 1,045 |
| Top of windshield | 1,394 | 1,365 |
| Closed top, highest point | 1,416 | 1,416 |

The trim strip drops from front to rear by 12.5 mm per meter in the photo. The fender, door and quarter panel strips lie on this straight line in the side view. The rear strip ends at y = 1,070 mm.

`lines.py` measures both sides on the evaluated mesh in 5 mm steps. `lines.json` contains the sections, `vergleich/lines_vor_strak.json` the measurement of the discarded version. The sagitta is the distance of the midpoint measurement from the line connecting two points each 50 mm away in the measurement direction. At the front door edge the largest sagitta dropped from 23.01 to 3.12 mm, on the hood 100 mm from the center from 1.08 to 0.22 mm. The measure also captures intentional curves and beads. At both wheel arches the sign now stays the same across the measured upper arc. The images under `vergleich/Strak_*` show both states from the same perspective.

### Wheels at Rest and in the Export

With the axle position unchanged, the rear edge of the front opening was too close to the tire. `fit.py` pulls it back by up to 38 mm and shifts the rear opening together with the fender skirt 29 mm rearward. The transitions fade out ahead of the door seams and the shoulder. The measured values in `fit_side.json` refer to the height match. For the finished openings `wheels.json` and `wheels_stand.json` apply. `lip_radius` is the distance from the hub to the visible edge in the side view, in millimeters. 0° points up, positive angles toward the rear. In profile, the rear wheel arch edge hides about 41 mm of the upper tire. This is not an intersection in space.

The [Firestone 721 LR78-15 at Coker Tire, item 62975](https://cokertire.com/firestone-steel-belted-721-75-inch-whitewall-lr78-15.html) serves as a size reference. Coker gives 28.78 inches overall diameter, 9.60 inches section width and 12.72 inches static radius for this reproduction. That corresponds to 731, 244 and 323 mm. The actual width depends on the rim and tire pressure, among other things.

`../atelier/wheels.py` shapes the sidewalls between rim flange and shoulder. The model has a 730 mm diameter and now a 244 mm section width instead of 215 mm. The outer sidewall sits about 14 mm further out on each side. The wheel centers stay on the factory track. Whitewall and chrome rings follow the wider whitewall variant in detail photos 06 and 07. The white stripe lies roughly between 225 and 265 mm radius. The linked comparison tire has a narrower stripe.

Master, motion study and DAE use round tires with 365 mm radius. The ground is at Z = 0, the closed roof at 1,416 mm. Only for the photo comparison does `stand(scene, True)` in `../atelier/stand.py` simulate the contact patch with the shape key `Stand | 323 mm` and raise `Slate` to Z = 42 mm. Then it is 1,374 mm to the roof skin. `stand(scene, False)` restores the working view. The export sets all four stand keys to zero. The actual deflection in the game must result from wheel load, tire pressure, tire construction and suspension.

`vergleich/Raeder_Foto30.png` shows the openings with identical hub positions. The photo's perspective is not rectified. From the `modell` folder the comparison can be repeated as follows:

```sh
python3 -I ../atelier/radvergleich.py vergleich/Rechts_vor_Radkorrektur.png L67_Rechts.png ../bilder/exterieur/30_conv_schwarz_serie_seite_links.jpg vergleich/Raeder_Foto30.png
```

The front view is scaled to the width at the bumper ends for comparison with `bilder/exterieur/25_conv_schwarz_serie_vorn.jpg`. The lower grille panels and the license plate area sit lower in the model than in the photo.

The frame rails under the floor have a flatter profile: bottom edge 45 mm higher, top edge 8 mm higher. In the middle they hang 55 mm below the rocker panel. Above the rear axle the frame sits 20 mm higher. Rear trailing arms, springs, dampers and connecting links are adapted to the new frame points.

## Drivetrain and Steering

The power flow follows the cutaway in the Shop Manual (p. 7-69, fig. 7-115): torque converter, chain to the offset transmission input, three-speed planetary gearbox, final drive under the engine, open differential, and on the right an intermediate shaft tube with support bearing. The half shafts have tripod joints inboard and ball-type CV joints with boots outboard (fig. 3-71). Every rotating or articulated part is a separate mesh with pivot and axis:

| Group | Meshes |
|---|---|
| Torque converter and chain | `torque_converter`, `sprocket_drive`, `sprocket_driven`, `morse_chain`, `chain_cover`, `bellhousing` |
| Transmission and final drive | `transaxle`, `thm425_pan`, `final_drive`, `extension_R`, `carrier_R` |
| Half shafts | `tripod_L/R`, `halfshaft_L/R` (right with vibration damper), `cv_outer_L/R`, `boot_inner_L/R`, `boot_outer_L/R` |
| Front wheel carriers and brakes | `knuckle_FL/FR`, `rotor_FL/FR` (internally vented, 35 cooling vanes), `caliper_FL/FR` (single-piston floating caliper with pads and two retaining bolts, Shop Manual fig. 5-2) |
| Steering | `saginaw_gear`, `steering_shaft`, `steering_segment_0…2`, `pitman_arm`, `idler_arm`, `idler_bracket`, `drag_link`, `tierod_L/R`, `steering_arm_L/R`, `steering_damper`, `steering_damper_rod`, `column_seal` |
| Hydraulics | `ps_reservoir`, `ps_plumbing` |
| Engine | `sump_500`, `starter_500`, `downpipe_L` |

`hardpoints.json` contains the joint and bearing points in millimeters: steering gear, pitman arm, tie rods, ball joints, half shaft joints, differential, control arm bushings, torsion bars, dampers as well as rear trailing arms and springs. The points are estimated from drawings, photos and clearance checks, not factory dimensions. For JBeam they are a starting point, not a substitute for measurements on the vehicle.

The steering geometry is calculated in `eld76_bewegung.blend`. The tie rods keep their length over the full steering travel. At 22° at the steering lever, the inner wheel steers 24.3°, the outer wheel 20.7°. The steering wheel turns 424° in the process, with the variable ratio of 20 : 1 at center and 16 : 1 at lock (steering gear). The values per frame are in `steering_sweep.json`. The full lock of the original is not documented; the study ends at 22°.

## Convertible Top

The master contains both states, open and closed. The motion is in a separate file so that export and master stay free of animation:

`eld76_bewegung.blend`, scene `Eldorado | UPP | Bewegungsstudie`, 24 frames per second:

| Frames | Sequence |
|---|---|
| 1–29 | Side windows move down |
| 30–126 | Top opens: pointed arch, vertical stack behind the rear seat, stowage in the top well |
| 126 | Top well cover appears |
| 157–213 | Steering left, center, right |

The sequence is based on the video `videos/02_verdeck_oeffnen_und_schliessen.mp4` (closing sequence 29–39 s, reversed). The frame is approximated as three rigid segments in side view: rear side rail at the main hinge, front side rail, front header. The fabric follows via 16 shape keys. When stowed, the segments are compressed to 47% of their length because the stack would otherwise not fit into the model's well. The real frame after Fisher Body fig. 8-83 is not replicated.

`clearance.json` records the top motion check from frame 30 to 125. On the body, contact remains at the top base. The number of intersections does not exceed the initial value during folding. The earlier contact with the rear wall at frame 83 does not occur in the new state. When steering from frame 157 to 213, tires and tie rods touch neither the wheel well nor the frame, stabilizer bar or control arm.

## Checks and Known Weaknesses

`topology.json` logs per mesh the triangle count, open edges, edges with more than two faces, loose vertices and non-manifold vertices. All four error counters are zero. This is not a check for self-intersections.

The eleven ribs of the front corner lamps in `parking_optics_L/R` are placed in a straight row by `details.py`. The lens of `corner_L/R` is wedge-shaped in top view, however, with the tip at x = ±0.92 m. The inner ribs therefore floated up to 20 mm in front of the lens, and at the tip they stuck 2 mm into it (note from Alex, 19 December). `../atelier/optics.py` pushes each rib onto the facet behind it, top and bottom separately, recessed 1.5 mm. It runs in `refine.py` after `fit`.

`audit.py` and `inspect_upp.py` check clearances with intersection tests between components. Intentional contacts are assembly joints: joints in their housings, ball joints in the steering knuckle, chain on the sprockets, hoses in their fittings. Genuine remaining defects:

- Alex raised `downpipe_L` by 57.63 mm. `upp.py` carries the offset into the geometry so that the flexbody origin stays at zero. The bottom edge is at Z = 189.8 mm, so about 148 mm above the ground at rest. In this position the pipe intersects the frame and the left torsion bar.
- At the front, wheel well liners and the attached beads in `core_support` overlap.
- The upper rear damper mounts protrude through the trunk floor.
- Rear ride height: Shop Manual fig. 3-2 requires 122 to 141 mm between frame and axle tube. The model has 67 mm. More is only possible if the floor of the top well and trunk is raised above the axle. The tub from the Max file sits too low there; the frame already cuts into it.
- The frame rails penetrate the simplified floor pan `underpan`, which extends all the way to the rocker panels.
- The folded top sits 60 to 75 mm higher above the rear deck than `top_well_cover` in the photo.

## Further Work for BeamNG

The DAE contains all variants. For the later JBeam assignment per configuration, reference only one top state. The pipeline does not export shape keys and animations. A moving top in the game would need its own JBeam nodes with driven beams on which the top hangs as a flexbody. This is not implemented.

`parts.json` lists for each mesh the collection, role, axis for rotating parts, the origin in meters, materials, bounds and triangle count. Coordinates: +X driver side, -Y forward, +Z up. Origin at ground level. The longitudinal position of the axles is derived from the profile, the wheelbase from the factory specifications.

`main.materials.json` maps the materials. `eld76_main` uses the first paint palette. The badges and the atlas for instruments and lights are packed in the master and stored separately as PNG for BeamNG. UV0 combines Max coordinates and new projections. Some Max islands overlap. Painted parts have a second projection for the palette. The wood grain is a Blender shader; the DAE uses the base color value instead.

For a drivable mod, JBeam structure, part slots, drivetrain, suspension, light and damage control as well as in-game tests are still missing.

## Repeating the Export

In the `modell` directory with Blender 5.3:

```sh
blender -b eld76_cadillac.blend --python-exit-code 1 -P collada.py
python3 check.py
blender -b eld76_cadillac.blend --python-exit-code 1 -P ../atelier/lines.py -- --dae lines_dae.json
```

`lines_dae.json` contains the same 20 sections as `lines.json`, directly from the DAE triangles. At the 3,280 measurement points the export deviates by at most 0.17 mm from the Blender master. This is a check of the mesh reduction, not a statement about dimensional accuracy relative to the original vehicle.

`collada.py` reduces the meshes part by part in a background process, triangulates and writes the DAE, the materials and `parts.json`. The master stays high-resolution. With `-- fullres` after the script name, the reduction is omitted. `check.py` checks the exported XML, index ranges, material references, dimensions and wheel centers. It also counts for each edge whether it occurs in exactly two triangles. On the workstation, the command for `blender` is `flatpak run org.blender.Blender`.

## Reconstruction from the Working State

`../atelier/assembled.blend` contains the parts extracted from the Max files and assigned before the detail work. Use a copy of the `atelier` folder. The scripts write their results next to themselves. The numbers after `soll_photo.py` are the wheel centers in the photo in pixels. `refine.py` calls `fit.py` before the build of drivetrain and steering. In this working folder:

```sh
uv run --with numpy --with pillow python -I soll_photo.py ../bilder/exterieur/30_conv_schwarz_serie_seite_links.jpg soll30.json 337.7 730 1100.7 730
blender --factory-startup -b assembled.blend --python-exit-code 1 -P refine.py -P audit.py -P inspect_upp.py -- master audit
blender --factory-startup -b eld76_cadillac.blend --python-exit-code 1 -P lines.py -- lines.json
blender --factory-startup -b eld76_cadillac.blend --python-exit-code 1 -P radprobe.py -- --loaded wheels_stand.json
blender --factory-startup -b eld76_cadillac.blend --python-exit-code 1 -P radprobe.py -- --unloaded wheels.json
blender --factory-startup -b eld76_cadillac.blend --python-exit-code 1 -P strak.py -- Strak
blender --factory-startup -b eld76_cadillac.blend --python-exit-code 1 -P motion.py
blender --factory-startup -b eld76_bewegung.blend --python-exit-code 1 -P clearance.py
blender --factory-startup -b eld76_cadillac.blend --python-exit-code 1 -P preview.py -- final Links Top Front Rechts Zu Cockpit Heck V8
```
