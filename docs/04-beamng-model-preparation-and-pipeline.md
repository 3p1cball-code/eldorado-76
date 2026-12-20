# 1976 Cadillac Eldorado — BeamNG: Model Preparation and Mod Pipeline

This document answers the question of how the 3D model and the mod for BeamNG need to be built and prepared. It supplements document 3 (`03-3d-model-and-beamng-implementation.md`), which provides the vehicle-specific data and JBeam starting values. The basis is the official BeamNG documentation pages, as of 18.12.2026 (documentation status: game version 0.40.2.0). The documentation is partly incomplete and maintained continuously; before exporting, it is worth comparing against the linked pages and current vanilla vehicles (`content/vehicles/*.zip`).

## 1. What was already there and what is added here

Already in the folder: dimensions, weights, engine and transmission data, chassis concept, torque curve, estimates for suspension and brakes, basic implementation notes on slots, structure and damage model (document 3).

This document adds the general pipeline: coordinates and scale, Blender requirements, mesh splitting, materials and textures, DAE export, mod folder structure, info and configuration files, JBeam skeleton as well as testing and acceptance. Ready-made metadata templates are in `quellen/beamng_vorlagen/`.

## 2. The pipeline in seven phases

| Phase | Result | Resources in the folder |
|---|---|---|
| 0. References and data | Dimensions, photos, drawings, starting values | `bilder/`, `docs/`, documents 1–3 |
| 1. Blockout in Blender | Body, wheelbase, wheels, main proportions at the correct scale and in the correct axis system | `bilder/blueprints/05_Referenzblatt…`, studio photos in `bilder/exterieur/` |
| 2. Detail model | Exterior, interior, engine bay, chassis; separate objects by assembly | Photos and factory drawings in `bilder/` |
| 3. Technical preparation | Flexbodies and props with correct origins, triangulation, materials, UVs, clean names | Sections 3–5 of this document |
| 4. DAE export | Collada file(s) in the vehicle folder | Section 4.6 |
| 5. Mod and JBeam build | Working vehicle with slots, chassis, drivetrain, wheels, panel deformation | Sections 6–7, data from document 3, vanilla JBeams as reference |
| 6. Testing and fine-tuning | Stable vehicle without spiking, plausible driving values, configurations and preview images | Sections 7.6 and 8 |

Experience shows that 50–75 % of the JBeam work goes into fine-tuning. The model and JBeam structure should therefore be cleanly named and built separately from the start.

## 3. Coordinates, scale and origin

BeamNG uses **SI units** (meters, kilograms) and a **Z-up** coordinate system. On the official coordinates page and in the Basic Car Tutorial, the following applies to vehicle space:

- **+X = left** (driver side on left-hand drive)
- **+Y = rear**
- **+Z = up**
- **Direction of travel = −Y** (so the front is the negative Y direction)

The vehicle origin is defined by the ref nodes (`ref:`, `left:`, `back:`, `up:`); `left` lies on +X, `back` on +Y, `up` on +Z from the `ref` node. In JBeam nodes, accordingly, negative Y values are at the front and positive values at the rear.

**Caution, documentation contradiction:** The "Modeling" page (as of June 2026) says in one place "The front of the vehicle needs to face towards Y positive", while the coordinates page and the Basic Car Tutorial state +Y = rear and front = −Y. The examples in the tutorial (front nodes with negative Y, rear nodes with positive Y) support +Y = rear. Before exporting in bulk, therefore, check on a vanilla vehicle or with a simple test cube in-game which direction the DAE is interpreted in, and choose the model orientation accordingly (in JBeam: front at −Y). This is the most important point to clarify before detailed work.

For the model in Blender:

- Metric system, 1 Blender unit = 1 m, scale 1.0; all objects at the end with scale 1, 1, 1 (apply transforms).
- Model centered on the X axis and roughly centered on the Y axis, origin at the vehicle center. Length 5.692 m, width 2.027 m, wheelbase 3.208 m. In the Blender master, the studio floor is at Z = 42 mm. With a wheel center at Z = 365 mm, this gives a 323 mm static loaded radius and a height of 1.374 m with the top closed. The DAE contains the round tires with a 365 mm radius and the ground at Z = 0. The total height there is 1.416 m (`modell/README.md`, dimension check).
- Tire radius LR78-15 approx. 0.365 m; track front 1.618 m, rear 1.615 m.
- **Flexbody origin** (body, doors, axle parts, etc.): 0, 0, 0, rotation 0, scale 1. If the origin is offset, the part appears offset in-game; apply it in Blender with `Strg+A → All Transforms`.
- **Prop origin** (rotating or animated moving parts such as steering wheel, fan, pedals, drive shafts): origin at the pivot point, local axis matching the rotation axis in-game.
- **Wheel origin**: exactly on the wheel rotation axis, centered in X, laterally centered on the rim/tire center.

## 4. Requirements for the 3D model

### 4.1 File format and basic rules

- BeamNG uses **Collada (`.dae`)**. Multiple DAE files per vehicle are allowed as long as they are in the vehicle folder or the `common` folder.
- **Every mesh needs a material.** Materials should never be double-sided (exceptions include tires), so visible interior sides need real back faces.
- **No LODs, no bones or animations, no safety belts.** Animations run in-game through props and JBeam.
- **Polygon count** follows newer vanilla vehicles (Vivace as a good reference level, Scintilla as the upper limit). BeamNG recalculates the position of every vertex during deformation; high vertex density is expensive and can lead to "spiking" in crashes. Give visible areas higher resolution and hidden mechanics lower.
- **Polyflow and edge loops** are important for clean reflections and deformation. Dents and panel gaps in less visible places can be baked as a normal map; on painted body surfaces, real 3D bevels are preferable because normal maps can cause reflection artifacts there. Weighted normals are allowed and often useful.
- **Triangulation:** The engine only supports triangles. In Blender, put a `Triangulate` modifier with `Keep Normals` on all objects. Also enable `Triangulate` during DAE export. Meshes from which normal maps are baked from high-poly to low-poly should already be triangulated.
- **Inner and outer surfaces** of thin sheet metal (door, hood, fender, trunk lid) should have the same topology so that the inner side does not poke through the outer side during deformation.

### 4.2 Naming

- Object names: **lowercase, snake_case, underscores only**, no special characters or spaces. Recommended pattern: `eld76_<part>[_<position>]`, e.g. `eld76_door_L`, `eld76_hood`, `eld76_fender_FL`.
- Position suffixes in uppercase: `F` = front, `R` = rear, `FL` = front left, `FR` = front right, `RL` = rear left, `RR` = rear right; where needed `L`/`R` for left/right.
- American English for part names (hood, trunk, fender, bumper, muffler), not British.
- Material names: `eld76_<type>`, e.g. `eld76_main`, `eld76_interior`, `eld76_mechanical`, `eld76_lights`, `eld76_glass`, `eld76_gauges`. A unique mod prefix prevents collisions with `common` materials and other mods.
- Every mesh needs its own unique name; every material slot is assigned cleanly in Blender.

### 4.3 Mesh splitting: flexbodies and props

- **Flexbodies** are deformable meshes bound to JBeam via node groups (body, doors, hoods, chassis parts, exhaust, etc.). Everything that can be removed, moves independently or is damaged must be its own object: doors, hood, trunk lid, fenders, bumpers, fender skirts, headlights, glazing, axles, struts, etc.
- **Do not split excessively:** pipes, hoses and small parts in the engine bay can be combined into one object `eld76_enginebay`. Symmetrical left/right parts, on the other hand, should stay separate because they are assigned to different node groups.
- **Deform groups** (e.g. light, glass) need separate objects with their own material because the material is swapped when damaged. A headlight typically consists of a bezel (body material), glass (glass material) and light surface (light material).
- **Props** are animated, non-deformable parts: steering wheel, pedals, fan, engine pulleys, drive shafts. Their origin is at the pivot point and their local axis points in the direction of rotation. According to the docs, the shifter/selector lever does not count as a prop.
- **Chassis:** all moving parts must be separate and correctly articulated; control arms and knuckles must not be merged. Shock absorbers consist of separate meshes for piston rod/upper eye, damper body/lower eye and spring (on a strut). Model ball joints and bolted connections simply but correctly; leave clearance for suspension compression, steering lock and wheel movement.
- **Drive shafts with constant-velocity joints (front-wheel drive):** as one mesh per side with joint heads and CV boots; no animation needed because the rotation is not visually noticeable. Classic prop shafts, in contrast, are props.
- **Transmission:** true to scale, with a bell-shaped housing at the engine (the flywheel/torque converter sits behind it).
- **Wheels and tires:** separate models for rim and tire, origin on the axis of rotation. Build high-poly, bake to low-poly. Rim and tire segments scale with wheel size; 15-inch rims need fewer segments than 20-inch rims. Hubcaps can sit on top as their own props/parts.
- **Lights:** fully three-dimensional with lens and chrome surface behind it, not as a flat texture.
- **Interior:** higher density at the front (dashboard, steering wheel, seats), lower at the rear and in the footwell. Seats, air vents and small details can come from high-poly bakes. All animated interior parts are props, except the selector lever.

### 4.4 Source .blend files and export collections

- One separate `.blend` file per vehicle model, per unique rim model and per tire model.
- Create separate collections in the `.blend` file: `Source` (source meshes not exported) and `Export` (all meshes to export). Inside `Export`, one collection per DAE file, named like the target path and filename of the DAE (e.g. `vehicles/eld76_cadillac/eld76_cadillac.dae`).
- For export, enable only the current export collection, disable all others, unhide all meshes in it and select only this collection and its contents.

### 4.5 DAE export settings (Blender, Collada)

- File → Export → Collada (`.dae`); the target folder is the vehicle folder.
- **Main:** enable `Selection Only`.
- **Geometry:** enable `Triangulate`; optionally `Apply Modifiers` (depending on the structure of the source file; in the older guide: under "Geom" tick `Apply Modifiers` and set to "Render").
- **Armature:** nothing selected.
- **Animation:** disable `Include Animations`.
- **Extra:** default values.
- Only triangles are exported; anything else may be triangulated by the exporter or importer differently than intended.

### 4.6 Materials and textures

- Define material names early because they are referenced in Substance Painter/material files and in JBeam. Pattern: `eld76_main`, `eld76_interior`, `eld76_mechanical`, `eld76_lights`, `eld76_engine`, `eld76_gauges`, `eld76_glass`, `eld76_grille`, `eld76_lettering`, `eld76_wheel`, `eld76_tire`, `eld76_wrap`.
- Create textures according to the PBR v1.5 system and Texture Cooker: PNG with suffix `.color.png` (8-bit RGB, color/emissive maps), `.data.png` (8-bit grayscale, e.g. metallic, AO), `.normal.png` (8-bit RGB). Power-of-two edge lengths only (e.g. 512, 1024, 2048, 4096), aspect ratio arbitrary.
- Do not create solid-color areas as a texture; use a color value in the material instead. No unnecessarily large textures for small parts. Do not overwrite textures from `common`; store custom textures in the vehicle folder. `null.dds`/`null_n.dds` and `glow = 1` are obsolete.
- Typical material types and reference sizes (from the official material overview): `main` 4096 × 2048 for body and painted exterior surfaces (UV0 normal maps, UV1 wrap UVs), `interior` 2048–4096² for dashboard, seats, steering wheel, `mechanical` 2048² for drivetrain, axles, suspension, tank, exhaust, frame, `engine`/`transmission` 1024–2048² for engine, transmission, radiator, pipes, `lights` 512–1024² (off/on/broken), `gauges` 1024 × 512 (lit/unlit), `glass` 1024–2048² with alpha (broken/unbroken), `grille` with alpha for grille and emblems, `lettering` 512–1024² with alpha, `wheel` 512–1024², `tire` 1024 × 512.
- Do not bake **colors** for the Eldorado into the `main` texture; control them via the Vehicle Paint System and the paint names in `info.json`/configurations (see the official paint docs and vanilla vehicles). The proposed colors in `quellen/beamng_vorlagen/info_main_vorlage_eldorado76.json` (Cotillion White, Phoenician Ivory, Firethorn, Crystal Blue Firemist, Sable Black) are starting values.

## 5. Proposed mesh splitting for the 1976 Eldorado

The names are proposals in the style of the official conventions; the `eld76_` prefix is used consistently. Assignment to JBeam groups happens later in the respective `.jbeam` file.

### Exterior (flexbodies)

| Object (proposal) | Contents | Notes |
|---|---|---|
| `eld76_body` | Base body without attachments: rocker panels, door openings, rear, front and rear sections; on the coupé also the fixed roof | Main group; inner and outer surfaces of thin sheet metal with the same topology |
| `eld76_door_L`, `eld76_door_R` | Doors with outer and inner panel, window frames on the coupé | Separate so they can open/fall off; frameless windows on the convertible |
| `eld76_hood` | Hood with inner reinforcement, hinge mounts | Can be broken/opened; hood ornament as its own small part or with the hood |
| `eld76_trunklid` | Trunk lid | On the convertible, include the top well cover/rear edge |
| `eld76_fender_FL`, `_FR` | Front fenders | 1976 with squared headlight openings at the front |
| `eld76_quarter_RL`, `_RR` | Rear fenders/side panels | With wheel arch and mounting surface for the fender skirt |
| `eld76_fenderskirt_L`, `_R` | Removable rear fender skirts | Separate parts, removable in-game; photos `bilder/karosserie/02…`, `bilder/detail/09…` |
| `eld76_bumper_F`, `eld76_bumper_R` | Bumpers with the visible vertical chrome guards | Model energy absorbers and brackets in JBeam |
| `eld76_grille` | Grille frame and egg-crate mesh | Grille as alpha material or as geometry with normal map; details from `bilder/detail/13…15` |
| `eld76_headlight_L`, `_R` | Headlight bezels, glass, light surfaces | Multiple materials (bezel, glass, light) separated according to deform group |
| `eld76_taillight_L`, `_R` | Tail lights with chrome bezels | `Eldorado` lettering possibly its own lettering material |
| `eld76_mirror_L`, `_R` | Outside mirrors with "Cadillac" lettering | Can be joined with the door or body; origin 0, 0, 0 |
| `eld76_antenna` | Telescopic antenna at front right | Optional as prop or flexible part |
| `eld76_convertible_top` | Closed fabric top with glass rear window, tension bows | Separate state with the top closed; see slot concept in Section 7.5 |
| `eld76_enginebay` | Hoses, cables, small parts in the engine bay | Combine to keep the object count low; air cleaner, radiator and engine can be separate parts |
| `eld76_emblem_*` | Crests, lettering, hood ornament | As lettering material or small separate meshes |

### Interior

| Object (proposal) | Contents | Notes |
|---|---|---|
| `eld76_interior` | Dashboard, door panels, rear bench, carpet, headrests, trim panels | Static interior parts; high density only at the front |
| `eld76_dashboard_wood` | Wood appliques | Own material `eld76_wood` or in the interior atlas; visible in the photo as a continuous strip |
| `eld76_seat_FL`, `eld76_seat_FR`, `eld76_seat_R` | Front seats (split) and rear bench | Upholstery with seam profile; high-poly bake possible |
| `eld76_steeringwheel` | Steering wheel with wood applique and crest | **Prop** with origin/axis of rotation at the steering column |
| `eld76_column_shifter` | Selector lever on the steering column | Not a prop according to the docs (animated differently) |
| `eld76_pedal_gas`, `eld76_pedal_brake` | Accelerator pedal, brake pedal | Props with pivot point; foot parking brake as its own part |
| `eld76_gauges` | Speedometer, fuel gauge, warning lights | Material `eld76_gauges` with lit/unlit textures |
| `eld76_radio`, `eld76_hvac` | Radio, climate control unit, air vents | Only moving buttons/flaps as props, the rest static |
| `eld76_top_well_cover` | Round cover in the top well recess | Visible with the top open; photos `bilder/interieur/22…23` |
| `eld76_trunk_trim` | Trunk trim, tool holder | Static |

### Chassis, drivetrain, wheels

| Object (proposal) | Contents | Notes |
|---|---|---|
| `eld76_engine_500` | 500 V8 with block, heads, intake manifold, carburetor, air cleaner, alternator, power steering pump, A/C compressor, exhaust manifolds | Engine and transmission materials; hoses/small parts possibly in `eld76_enginebay` |
| `eld76_transaxle` | THM 425 transmission housing | `eld76_bellhousing`, `eld76_chain_cover` and `eld76_final_drive` are separate meshes. Installation dimensions estimated. |
| `eld76_halfshaft_L`, `_R` | Front drive shafts with inner tripot joint, outer ball joint, CV boots | One mesh each, no animation needed; right shaft with torsional damper |
| `eld76_suspension_F` | Upper and lower control arms, knuckles, torsion bars, stabilizer bar, subframe/brackets | Split into movable individual parts (control arms, knuckles, drop links, steering linkage) |
| `eld76_steering_linkage` | Pitman arm, idler arm, center link, tie rods, steering damper | Moving parts separate; tie rods separately |
| `eld76_brake_F` | Front brake discs (floating), calipers, hubs | Disc and caliper separate; caliper can stand still or move with the suspension |
| `eld76_spring_F_L/R` | Front torsion bar springs (visible part) | As spring element in JBeam; mesh can be joined with the control arm or separate |
| `eld76_rearaxle` | Rear live axle with tube, knuckles, brake discs, mounts | One rigid component in JBeam, in the mesh possibly with brakes |
| `eld76_brake_R` | Rear calipers with integrated parking brake, cables | Calipers and cables separate where they move |
| `eld76_link_R_upper_L/R`, `eld76_link_R_lower_L/R` | Four rear trailing arms | Movable, left/right separate |
| `eld76_spring_R_L/R` | Rear coil springs | Spring and damper separate |
| `eld76_damper_R_L/R` | Rear Superlift air shock absorbers | Piston rod and damper body separate |
| `eld76_exhaust` | Downpipes, converter, intermediate pipe, transverse muffler, resonator, tailpipe | Can be split into segments; observe heat shielding |
| `eld76_fueltank` | Tank under the trunk, filler pipe | In JBeam with fuel container beams; photos `bilder/fahrwerk/03…06` |
| `eld76_wheel_15x6jk` | 15-inch steel rim with full hubcap | Own rim `.blend`; origin on axis of rotation; hubcap possibly its own prop |
| `eld76_tire_lr78_15` | Whitewall tire LR78-15 | Own tire `.blend`; origin on axis of rotation, moderate segment count |

## 6. Mod folder structure and metadata

### Folder structure (unpacked)

```
%localappdata%\BeamNG.drive\<version>\mods\unpacked\eld76_cadillac\
└── vehicles\
    └── eld76_cadillac\
        ├── eld76_cadillac.dae          (or multiple DAE files)
        ├── eld76_cadillac.jbeam        (main file; further .jbeam files by assembly)
        ├── main.materials.json
        ├── info.json                   (vehicle info for the vehicle selector)
        ├── eld76_conv.pc               (configuration, created/adjusted by the game)
        ├── info_eld76_conv.json        (configuration info)
        ├── eld76_conv.jpg              (preview image, created and scaled down by the game)
        └── textures\                   (custom textures only, if needed)
```

- The folder name under `vehicles/` is the internal vehicle name and is used in the `model` field of the `.pc` file. It should be unique and not collide with vanilla names.
- The `.jbeam` files can be split arbitrarily; splitting by assembly makes sense (chassis, front suspension, rear axle, engine, transaxle, brakes, wheels, body parts, interior, tank, exhaust). The game loads every file.
- **`info.json`** (vehicle level) defines make, name, type, default configuration (`default_pc`), default colors and the list of available paints. Template: `quellen/beamng_vorlagen/info_main_vorlage_eldorado76.json` and official examples `info_template.json`, `info_example.json`.
- **Configurations** (`.pc`) are best assembled in-game via the Parts Selector and saved under "Save/Load"; the game creates the `.pc`, preview image and `info_<config>.json`. For mods, according to the docs, remove the `paints` and `licenseName` fields from the `.pc` so that color and license plate are not locked in; the colors then come from `info.json` or `info_<config>.json`.
- **`info_<config>.json`** contains, among other things, configuration name, description, `Drivetrain` (here `FWD`), `Fuel Type` (`Gasoline`), `Induction Type` (`NA`), `Propulsion` (`ICE`), `Transmission` (`Automatic`), weight, power, torque, top speed (in m/s) and the acceleration/braking values. These values can be overwritten by the game's automatic test routine; the template `info_config_vorlage_eldorado76_conv.json` contains starting values (190 hp ≈ 193 PS, 488 Nm, 2,350 kg, 50 m/s ≈ 180 km/h, 0–100 km/h 11.8 s as an estimate).
- Generate **preview images** in the showroom with the thumbnail generator and scale them down to a sensible size as JPG.
- **`main.materials.json`**: all custom materials of the vehicle; for the format, consult the official material docs and vanilla vehicles. Rough structure and material names should be settled before modeling.

### Templates in the folder

`quellen/beamng_vorlagen/` contains:

- `info_template.json`, `info_example.json` – the official info examples from the BeamNG documentation page (configuration info and vehicle info).
- `info_main_vorlage_eldorado76.json` – filled-in vehicle info template (make Cadillac, model "Eldorado (1976)", default configuration `eld76_conv`, five contemporary colors as starting values).
- `info_config_vorlage_eldorado76_conv.json` – filled-in configuration info template ("Convertible 500 V8", FWD, 193 PS, 488 Nm, 2,350 kg, years 1976).
- `README.md` – notes on which fields should be checked and overwritten by the automatic test routine.

The templates are not a finished mod and contain no `.jbeam` or `.dae` files.

## 7. JBeam skeleton for the Eldorado

### 7.1 Structure: nodes, beams, triangles, ref nodes

- The backbone is the Eldorado's ladder frame: two front frame rails, rocker panels or frame sides, crossmembers, rear frame. Add body nodes for the outer skin, doors, hood, trunk and fender skirts.
- For the basic structure, a width of 3–4 nodes is usually sufficient; longitudinal density is of a similar order. More nodes mean more weight and worse stability; the "Weight Budget" limit and node density are a compromise between deformation quality and manageability. The JBeam structure does not need to follow the body exactly, only to represent collision and deformation plausibly.
- **Node names** with a scheme and left/right symmetry: e.g. `fr` for frame, `bd` for body, `en` for engine, `r`/`l` suffixes. Choose collision groups (`group`) so that flexbodies can reference them.
- Distribute **node masses** so that total weight (approx. 2,350 kg) and axle loads (58 : 42) are correct. Heavy nodes for engine/transaxle at the front, body, tank at the rear; distribute detail masses across many small nodes. Check total weight and distribution in the debug mode (Node Weights).
- **Beams** for the structure with high stiffness and low deformability, for the body outer skin softer and breakable (`beamStrength` limited, `breakGroup` per panel). Detach doors, hood and trunk lid via break groups. Flat panels get rigidifier nodes with collision-free nodes so they do not fold into themselves.
- **Triangles** serve collision, drag (`dragCoef`) and the ground model. Observe counterclockwise order of the nodes. With the top open and closed, the top's drag contribution can be adjusted via different triangle sets or `dragCoef` (c_w ≈ 0.52 closed, approx. 0.55 open; estimate).
- **Ref nodes**: `ref`, `left`, `back`, `up` as well as the front corner nodes (`leftCorner`, `rightCorner`) for checkpoints; `left` on +X, `back` on +Y, `up` on +Z. Camera and vehicle orientation depend on them.

### 7.2 Parts and slots

- The main part (`slotType: "main"`, e.g. `eld76_chassis`) contains the slots table and the base nodes. All other parts hang below it as slots: engine, transaxle, half shafts, front axle, rear axle, springs, dampers, brakes, steering, wheels, tank, exhaust, body parts, interior, top.
- Each part has a unique internal name and a `slotType` assignment; several parts with the same `slotType` appear as alternatives in the Parts Selector. Configuration files select parts via `parts: { slotType: partName }`.
- Recommended part groups for the Eldorado: `eld76_engine_500_carb` (and optionally `_efi`), `eld76_transaxle_thm425`, `eld76_halfshaft_L/R`, `eld76_suspension_F` (with sub-parts for control arms, knuckles), `eld76_steering`, `eld76_brake_F`, `eld76_rearaxle`, `eld76_suspension_R` (trailing arms, springs, dampers), `eld76_brake_R`, `eld76_fueltank`, `eld76_exhaust`, `eld76_wheels` (rim/tire), `eld76_body`, `eld76_doors`, `eld76_hood`, `eld76_trunklid`, `eld76_bumper_F/R`, `eld76_lights`, `eld76_interior`, `eld76_top_soft` and `eld76_top_open`.

### 7.3 Chassis

- **Front:** double wishbone as movable arms (upper/lower control arms, knuckles, tie rod); torsion bar spring as a spring with the wheel rate derived from document 2 (approx. 35 N/mm, estimate); stabilizer bar; shock absorbers as bounded beams with a damping curve; ball joints, brakes and hubs at the knuckles. The attachment points must match the mesh (flexbody follows the node group).
- **Rear:** live axle as one rigid node group; four trailing arms (two upper, two lower) as movable links; coil springs approx. 24 N/mm (estimate); stabilizer bar; Superlift dampers. The axle must travel as a whole and must not twist.
- **Steering:** Pitman arm on the steering gear, idler arm, center link, tie rods to the knuckles; ratio 20 : 1 center / 16 : 1 lock; steering damper via damping. No four-wheel steering.
- **Brakes:** four disc brakes with the starting values from document 3 (front approx. 3,500 Nm, rear approx. 1,800 Nm per wheel, balance 65–70 % front), parking brake on the rear calipers. Hydro-Boost as brake boost; no ABS.
- **Automatic level control:** omit for the first pass and set the ride height correctly; optionally add as slow height control (4–18 s) with limited adjustment travel.

### 7.4 Drivetrain (front-wheel drive, longitudinal, transaxle)

- Engine longitudinal at the front, behind it the automatic transmission with differential at the front; there is **no prop shaft to the rear**. The rear axle is undriven.
- Power flow in JBeam: engine → automatic transmission (3 gears: 2.48 / 1.48 / 1.00) → front differential (2.73 : 1) → half shafts (`eld76_halfshaft_L/R`) → knuckles. The chain in the THM 425 and the offset differential do not need to be modeled as separate mechanics; the overall ratio and the torque curve from document 3 are sufficient.
- Open differential (no limited-slip differential), torque converter automatic with soft, early upshifts; shift points as starting values from document 3 (part throttle approx. 24 and 48 km/h, full throttle approx. 71–77 and 124–134 km/h).
- Engine: 500 V8, idle 600 rpm, peak 488 Nm at 2,000 rpm, 142 kW at 3,600 rpm, limiter approx. 4,600 rpm (estimate). Enter the torque curve from document 3 as data points (check the exact syntax of the engine section for the game version in use).
- Tank as a sealed component with fuel container beams (`containerBeam`), capacity 104 l, position behind the rear axle under the trunk.

### 7.5 Wheels, tires, convertible top and weight

- Rim `eld76_wheel_15x6jk` (15 × 6 inch) and tire `eld76_tire_lr78_15` as separate wheel parts; tire radius 0.365 m, friction coefficients from document 2 (dry 0.85–0.95, wet 0.55–0.65, estimate). Wheel mass close to typical steel rims with hubcap and tires (approx. 20–24 kg per wheel, estimate).
- Convertible top: two states as alternative parts in slot `eld76_top` (closed: `eld76_top_soft`, open: `eld76_top_open` with top well cover). Estimated added/reduced weights and centers of gravity in documents 1/2. With the top open, the visible mechanism can lie in the top well as rigid parts.
- Check target weight and axle load distribution in debug mode after the first assembly and correct them via node weights.

### 7.6 Testing and debugging

- After changes to JBeam files, reload in-game with `Strg+R`; check JBeam syntax and structure with the VS Code JBeam plugin.
- Debug views (default keys): `Strg+M` nodes, `Strg+N` node text (names, weights, groups), `Strg+B` beams (including stress, displacement, deformation, break groups, deform groups), `Strg+K` node debug text, `Strg+T` triangles. Slow motion via `Alt+Pfeil hoch` or the environment menu.
- Typical faults: oscillation/vibration (too high `beamSpring`/`beamDamp` or node weights too low, visible in forces mode), mesh offset (flexbody origin not at 0, 0, 0), props at the wrong pivot point, see-through surfaces (missing back faces), spiking during deformation (topology too dense or poor polyflow), wrong camera/orientation (ref nodes).
- Tests: spawn without error messages and without twitching; check ride height and wheel position (wheels on the ground, stock height); check all moving parts for clipping during suspension compression, steering lock and wheel rotation; brakes, throttle, reverse gear, kickdown; top states; light and heavy collisions (barrier, post, front and rear impact, roof impact on the coupé); long-distance run on uneven road for droning and oscillation; keep an eye on framerate and draw calls for performance.
- Use the official "common issues" and debug pages as well as the automatic test routine for info files (acceleration, brakes, top speed, off-road).

## 8. Acceptance checklist

### Before the first export

- [ ] Blender scene metric, scale 1, all transforms applied.
- [ ] Orientation and origin clarified per Section 3 (+X left, +Y rear, +Z up, front = −Y; documentation contradiction checked).
- [ ] Length 5.692 m, width 2.027 m, height 1.374 m, wheelbase 3.208 m, track 1.618/1.615 m, tire radius ≈ 0.365 m checked.
- [ ] Wheels stand on the ground at Z = 0, body centered.
- [ ] All removable/moving parts are separate objects with clean names (`eld76_…`, snake_case).
- [ ] Flexbodies: origin 0, 0, 0, rotation 0, scale 1; props: origin and local axis at the pivot point; wheels: origin on the axis of rotation.
- [ ] All surfaces on visible inner sides have back faces; no double-sided materials except tires.
- [ ] Every mesh has a material; material names with `eld76_` prefix; textures named by `.color/.data/.normal` and in power-of-two sizes.
- [ ] `Triangulate` modifier with `Keep Normals` on all objects; visible body surfaces with 3D bevels where needed.
- [ ] Export collection named like the DAE file; `Source` collection separate; export only with the export collection selected.
- [ ] DAE export: Collada, `Selection Only`, `Triangulate`, no animation, no armature.

### Before the first spawn and at acceptance

- [ ] Mod folder structure correct (`mods/unpacked/<mod>/vehicles/<vehicle>/…`), DAE, JBeam, `main.materials.json`, `info.json` present.
- [ ] Vehicle loads without errors in the console; ref nodes and camera are correct.
- [ ] Wheels stand on the ground, correct ride height, no mesh offset.
- [ ] No vibration, oscillation or exploding on spawn; node weights and forces checked.
- [ ] Suspension compresses and steers without clipping; collisions with body and wheels plausible.
- [ ] Engine, automatic transmission, differential and half shafts work; brakes and parking brake act; no ABS.
- [ ] Doors, hood, trunk, fender skirts and bumpers detach plausibly in collisions; top states switchable.
- [ ] Lighting, instruments and interior work; no missing textures.
- [ ] Configurations (`.pc`, `info_<config>.json`, preview images) present and visible in the vehicle selector; `paints` and `licenseName` removed from the `.pc` files.
- [ ] Info values (weight, power, 0–100 km/h, braking distance, top speed) reconciled with the automatic test routine or marked as estimates.

## 9. Official sources

All accessed on 18.12.2026; the docs reflect game version 0.40.2.0.

- Modeling (Vehicle Art Manual): https://documentation.beamng.com/modding/vehicle/vehicle-art/modeling/
- Vehicle Modeling Guidelines: https://documentation.beamng.com/modding/vehicle/vehicle_modeling/
- Coordinate systems: https://documentation.beamng.com/modding/vehicle/coordinate_systems/
- Final Mesh Splitting: https://documentation.beamng.com/modding/vehicle/vehicle-art/final-mesh-splitting/
- Materials: https://documentation.beamng.com/modding/vehicle/vehicle-art/materials/
- Organization and Naming: https://documentation.beamng.com/modding/vehicle/vehicle-art/organization-and-naming/
- Optimized Material and Model Setups: https://documentation.beamng.com/modding/vehicle/vehicle-art/optimization/optimized-setups/
- Vehicle Paint System: https://documentation.beamng.com/modding/vehicle/vehicle_paints/
- Introduction to JBeam: https://documentation.beamng.com/modding/vehicle/intro_jbeam/
- JBeam Syntax: https://documentation.beamng.com/modding/vehicle/intro_jbeam/jbeamsyntax/
- Debug tools: https://documentation.beamng.com/modding/vehicle/intro_jbeam/debugtools/
- Part/Slot system: https://documentation.beamng.com/modding/vehicle/intro_jbeam/partslotsystem/
- Making configurations and info files: https://documentation.beamng.com/modding/vehicle/tutorials/configs/
- Basic Car Tutorial: https://documentation.beamng.com/modding/vehicle/tutorials/basic_car_tutorial/
- Getting Started (Software): https://documentation.beamng.com/modding/vehicle/tutorials/getting_started/
- Official Blender JBeam Editor: https://github.com/BeamNG/Blender-JBeam-Editor

Note: According to its own statement, the BeamNG documentation is partly incomplete and under active development. Field names, material formats and export details can change between game versions; in case of doubt, unpack and compare a current vanilla vehicle from `content/vehicles` as a reference.
