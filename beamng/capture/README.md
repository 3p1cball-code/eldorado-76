# In-game screenshot capture mod

`scripts/modScript.lua` and `lua/ge/extensions/eld76shots.lua` form a small
BeamNG.drive mod that drives the running game for screenshots: it starts
freeroam on a given level, spawns the Eldorado with the chosen paints, opens or
closes the top, positions the photomode free camera relative to the car, sets
the time of day and saves the frames with the built-in screenshot function.

Usage:

1. Copy this folder to `<userpath>/mods/unpacked/eld76_shots/`.
2. Edit `CFG` at the top of `lua/ge/extensions/eld76shots.lua`: level, paints
   (`paintName`, `paint2Name`, `paint3Name`), `openTop`, and the shot list
   (`time` is BeamNG's day fraction, 0 = noon, 0.245 = sunset, 0.5 = midnight;
   camera `a` is metres ahead of the car, `b` metres to its right, `c` metres
   above the ground; `ta/tb/tc` is the look-at point; `fov` in degrees).
3. Start the game with that userpath. The extension logs `ELD76SHOTS ALL DONE`
   to the game log when the list is finished.
4. To hide the HUD apps, mark them as removed in
   `<userpath>/settings/ui_apps/layouts/default/freeroam.uilayout.json`
   (`"apps": []` plus `"removedApps": { ... true }` for each app, see
   `appLayouts.lua` of the game). Restore the original file afterwards.
5. The screenshots are written to `<userpath>/screenshots/<year>-<month>/`.
   The frames in `../` were cropped by 48 px at the top to remove the
   corner status icons that BeamNG draws over the paused scene.

The screenshot from the game are 2808 x 1372 pixels (the window size of the
capture machine); the files in `../` are 2808 x 1324 after the crop.
