# Project history

The 1976 Eldorado was modelled in 3ds Max between 2008 and 2012, with a few later
edits up to 2016. In December 2026 the model was rebuilt in Blender by the author
with AI support (opencode) as the final remodel and turned into a BeamNG.drive
mod. The dates below come from the file timestamps of the original project
folders (`projekte/cadillac` and `projekte/cadillac eldorado 1976 II` in the
author's archive on VEGA). All images are the author's own renders from the
respective stage.

The original archive is about 90 GB (render sequences, global illumination
caches, scene files, textures). It stays on the archive drive and is not part
of this repository. A selection of Max milestones, the current Blender masters,
the test cuts of the animation and the BeamNG mod are published via the
releases.

## Timeline

| Date | Milestone |
|---|---|
| 2008-09-03 | Blueprint references collected (side and front views) |
| 2008-09-06 | First finished renders of the early model on a studio floor |
| 2008-11-04 | First animation test `Animation_01.AVI`: the model orbits over a checkered floor |
| 2009-05-08 | `eldorado.max` in 3ds Max; front render and wireframe |
| 2009-06-18 | Interior render |
| 2009-12-28 | First animation scene `eldorado01_animation.max` |
| 2010-04-17 | `eldorado01.max` |
| 2010-05-31 to 2011-11-26 | Model series `eldorado_01.max` to `eldorado_44.max` (57 versions in `Modelle/Eldorado`) |
| 2010-06-25 | Test animation of the convertible top |
| 2012-01-10 | High-detail model `eldorado_45.max` to `eldorado_47.max` (150 MB each) |
| 2012-01-24 to 2012-08 | Ten scene files `new_eldo_01.max` to `new_eldo_10.max` (about 385 MB each) for the King of the Hill animation |
| 2012-01-26 | Rigged model `eldorado_47_rigged.max`; high-resolution stills |
| 2012-02-12 to 2012-07-28 | Four V-Ray animation sequences (`new_eldo_01_02`, `_02`, `_03`, `_04`), 1280 x 720, about 11,900 frames in total (55 GB) |
| 2012-02-14 to 2012-07-28 | Premiere test cuts of the King of the Hill animation (`cut_test.mp4`, `20120511_cuttest.mp4`, `20120728_cuttest.mp4`); the 2012 teaser renders contain black frames only |
| 2012-07-29 | Studio panorama `Eldo_studio.jpg`, 7680 x 1080, two side views |
| 2012-09-09 | `eldorado_4_roman.max` |
| 2015-11-12 | First test render with Corona and scene `eldorado_corona_70s.max` |
| 2016-08-09 | `eldorado_corona.max`, the last 3ds Max edit of the Corona remodel |
| 2026-12-18 | Reference collection and technical documentation assembled (shop manual, body manual, brochures, photos) |
| 2026-12-19 | Own remodel in Blender 5.3: master `eld76_cadillac.blend`, movement study `eld76_bewegung.blend`, Collada export |
| 2026-12-20 | BeamNG.drive mod built from the export and developed to round 13 |

## 2008 to 2010: first model in 3ds Max

![First studio render, September 2008](images/2008-09-red-render.jpg)
*September 2008: early render on a studio floor.*

![Gold wheels test, September 2008](images/2008-09-gold-wheels.jpg)
*September 2008: wheel and colour test.*

![Animation test, November 2008](images/2008-11-animation-test.jpg)
*November 2008: frame of the first animation test on a checkered floor.*

![Front render, May 2009](images/2009-05-front-render.jpg)
*May 2009: front view of the model state `eldorado.max`.*

![Wireframe, May 2009](images/2009-wireframe.jpg)
*May 2009: wireframe of the grille and bumper.*

![Interior, June 2009](images/2009-06-interior.jpg)
*June 2009: first interior render.*

![Convertible top test, June 2010](images/2010-06-top-animation-test.jpg)
*June 2010: viewport test of the folding top animation.*

## 2012: King of the Hill

The 2012 project carries the working title **King of the Hill**: the red
convertible arrives at a house on a hill. Alex used the name in a 2012
interview with xoio ("The Eldorado story is not completed yet, this was just the
beginning of the history of the King of the Hill",
[xoio-air.de](https://xoio-air.de/2012/artists-feature-alexander-riedel/)).
Four V-Ray animation sequences were rendered between February and July 2012 and
cut in Premiere; the three test cuts are attached to the release.

![High-resolution still, February 2012](images/2012-02-still-driveway.jpg)
*February 2012: high-resolution still of the house set.*

![High-resolution still, February 2012](images/2012-02-still-interior.jpg)
*February 2012: interior still.*

![Animation frame, February 2012](images/2012-02-animation-driveway.jpg)
*February 2012: frame 150 of the first animation sequence.*

![Animation frame, April 2012](images/2012-04-animation-front.jpg)
*April 2012: frame of the second sequence, front detail.*

![Animation frame, May 2012](images/2012-05-animation-interior.jpg)
*May 2012: frame of the third sequence, interior.*

![Cut test, May 2012](images/2012-05-cuttest-interior.jpg)
*May 2012: frame from the interior test cut.*

![Animation frame, July 2012](images/2012-07-animation-rear.jpg)
*July 2012: frame of the fourth sequence, rear view with the top closed.*

![Edit frame, July 2012](images/2012-07-cuttest-frame.jpg)
*July 2012: frame from the last test cut.*

![Studio panorama, July 2012](images/2012-07-studio-panorama.jpg)
*July 2012: studio panorama, 7680 x 1080, two side views of the finished 3ds Max model.*

## 2015 and 2016: Corona remodel

In November 2015 the model was reworked for Corona Renderer. The scene
`eldorado_corona_70s.max` and a first test render date from then; the last 3ds
Max edit is `eldorado_corona.max` from August 2016. Both files are in the
release asset `eldorado-corona-remodel-2015-2016.zip`.

![Corona test, November 2015](images/2015-11-corona-test.jpg)
*November 2015: test render of the front end with Corona.*

## December 2026: final remodel in Blender and BeamNG mod

The final model is the author's own remodel in Blender 5.3 from December 2026,
built with AI support (opencode). The master scene is split into collections
for body, brightwork, interior, powertrain, chassis, running gear, wheels, open
and closed top, and fender skirts. The export for BeamNG is written by
`modell/collada.py`, and the BeamNG mod is built from it.

The current renders and in-game screenshots are in [`../renders`](../renders)
and [`../beamng`](../beamng); the model and mod documentation is in
[`../docs`](../docs), [`../modell/README.md`](../modell/README.md) and
[`../physik/README.md`](../physik/README.md).
