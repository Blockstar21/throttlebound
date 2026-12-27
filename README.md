# Throttlebound (working title)

One racing game for every kind of racing. You pick the type on the title screen. Street and off-road are playable; dirt bikes, stock cars and open-wheel are listed as coming. Runs in the browser on Quest (WebXR), phones, computers and Bluetooth controllers. No build step: any static host will serve it.

Everything you see and hear is original and made by the scripts in `tools/`: cars, tracks, names, textures and sounds. The driver and spectators start from the CC0 MakeHuman base mesh.

## Where things are
- `js/title.js` name, save id, public link, and the list of racing types. A type goes live when `ready` is true and it has a course and vehicles. **Never change SAVE_ID.**
- `js/physics.js` the driving: a rigid body on four sprung wheels at 240 steps a second. `VEH` holds each vehicle's numbers. No graphics in this file, so a server or another client can run it.
- `js/track.js`, `js/courses.js` track lines, width, banking, jumps, the fast line. `js/ai.js` rival drivers (they use the same car physics). `js/race.js` start, laps, places, ghost, patrol cars.
- `js/world.js`, `js/scene.js` surfaces, sky, sea, scenery. `js/car.js`, `js/carview.js` car paint, cockpit, wheels, driver. `js/fx.js` smoke, dust, sparks, skid marks. `js/post.js` glow, sun shafts, speed blur (flat screens only).
- `js/ui.js` every screen, drawn on one canvas that is also the panel in the headset. `js/vr.js` seat, hands on the wheel, comfort shade, pointer. `js/input.js` touch, keys, controller. `js/save.js` saves.
- `game-accounts/` shared sign-in, share and Home Screen kit. Sign-in stays hidden until `firebase-config.js` is filled in.

## Controls
- Keys: arrows or WASD, Space hand brake, Shift nitro, C view, R back on track, Q/E gears, Esc pause.
- Controller: left stick, right/left trigger gas and brake, A nitro, B hand brake, Y view, bumpers gears, Start pause.
- Touch: slide the left thumb to steer, pedals on the right.
- Quest: squeeze both grips on the wheel and turn it, or use a thumbstick. Right trigger gas, left trigger brake, A nitro, B hand brake, X back on track, Y pause, press a stick to recenter.

## Adding a type
1. Vehicle numbers in `VEH`, a body in `tools/cars.mjs` or `tools/parts.mjs`. 2. A course in `js/courses.js`, then `tools/bake_world.mjs <id>` and `tools/light.py`. 3. Flip `ready` in `js/title.js`.
- Dirt bikes need a two-wheel lean model, a rider and handlebars for the headset.
- Stock cars need a banked oval (track banking is already in `track.js`), pack drafting (slipstream is in `race.js`) and pit rules.
- Open-wheel needs a circuit, stronger downforce (`df`), and an open cockpit.

## Playing with friends (not built)
Physics and race rules have no graphics in them and take plain inputs, so cars from other players can be added to `Race.cars`. It needs a small server, a lobby link, and smoothing for remote cars.

## Tools
`node tools/lap.mjs cape kestrel 2` headless laps. `tools/play.mjs` plays the real game in a test browser and takes pictures. They use npm packages: three, meshoptimizer, three-mesh-bvh, @sparticuz/chromium, playwright.
