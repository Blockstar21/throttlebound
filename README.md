# Throttlebound

One racing game for every kind of racing. You pick the type on the title screen. Street, buggies, dirt bikes, stock cars and open-wheel are all playable. Runs in the browser on Quest 1, 2 and 3 (WebXR), phones, computers and Bluetooth controllers. No build step: any static host will serve it.

Everything you see and hear is original and made by the scripts in `tools/`: cars, tracks, names, textures and sounds. The driver and spectators start from the CC0 MakeHuman base mesh.

## Where things are
- `js/title.js` name, save id, public link, and the list of racing types. A type goes live when `ready` is true and it has a course and vehicles. **Never change SAVE_ID.**
- `js/physics.js` the driving: a rigid body on four sprung wheels at 240 steps a second. `VEH` holds each vehicle's numbers. No graphics in this file, so a server or another client can run it.
- `js/track.js`, `js/courses.js` track lines, width, banking, jumps, the fast line. `js/ai.js` rival drivers (they use the same car physics). `js/race.js` start, laps, places, ghost, patrol cars.
- `js/world.js`, `js/scene.js` surfaces, sky, sea, scenery. `js/car.js`, `js/carview.js` car paint, cockpit, wheels, driver. `js/fx.js` smoke, dust, sparks, skid marks. `js/post.js` glow, sun shafts, speed blur (flat screens only).
- `js/ui.js` every screen, drawn on one canvas that is also the panel in the headset. `js/vr.js` seat, hands on the wheel, comfort shade, pointer. `js/input.js` touch, keys, controller. `js/save.js` saves.
- `game-accounts/` shared sign-in, share and Home Screen kit. Sign-in stays hidden until `firebase-config.js` is filled in.

## The Quest 1 rule
**Every change must still run on the original Quest, and on Quest 2 and 3.** Before shipping, race both tracks with `tools/headset.mjs` as `quest1`, police on, and count what is drawn.
- Three picture levels: `high` (computers), `low` (phones, Quest 2 and newer) and `lite` (the original Quest, or a headset that can't be recognised). `js/tier.js` picks one from the browser and graphics chip and remembers what a headset coped with. Players can choose in Settings, Picture. `?gfx=lite|low|high` forces one.
- `lite` lives in `js/tiny.js`: light comes from the baked map, no live shadow pass, no second view for mirrors, a sky painted once, no glow pass. Its shapes are `assets/lite*.bin`, made by `node tools/lite.mjs`; **run that again after `cars.mjs`, `parts.mjs`, `props.mjs` or `bake_world.mjs`**.
- `pace()` in `js/main.js` drops distance, detail and effects when a headset misses frames, and brings them back slowly.
- Aim to stay under about 180 draws and 400,000 triangles for both eyes in `lite`. Measured on the start line, the heaviest moment, then while racing:

| both eyes, every pass | before | now (`lite`) |
|---|---|---|
| Coast, start line | 636 draws, 1,370,000 triangles | 172 draws, 384,000 |
| Coast, racing | 322 draws, 606,000 | 126 draws, 221,000 |
| Desert, start line | 257 draws, 1,127,000 | 100 draws, 264,000 |
| Desert, racing | 193 draws, 615,000 | 96 draws, 187,000 |

- No WebGPU, and no newer browser feature without a check first. Code must parse as ES2020 (no `||=`). If something is missing, `index.html` says so in plain words; never a black screen.
- Keep shapes rounded in `lite` too: lamps, tyres and the wheel in front of the driver keep more detail than the rest.
- Real frame rates have not been measured here: the numbers come from a simulated headset.

## Controls
- Keys: arrows or WASD, Space hand brake, Shift nitro, C view, R back on track, Q/E gears, Esc pause.
- Controller: left stick, right/left trigger gas and brake, A nitro, B hand brake, Y view, bumpers gears, Start pause.
- Touch: slide the left thumb to steer, pedals on the right.
- Quest: squeeze both grips on the wheel and turn it, or use a thumbstick. Right trigger gas, left trigger brake, A nitro, B hand brake, X back on track, Y pause, press a stick to recenter.
- Quest on a bike: squeeze both grips on the handlebars, then push one end away or press it down to lean that way. Leaning your own body adds to it. A thumbstick works too.

## Dirt bikes
- `js/bike.js` is the ride: two wheels, a lean kept apart from the body's heading, jumps, slides and falls. `make(spec, track)` returns a bike or a car from `wheels` in `VEH`.
- `js/bikeview.js` draws bike and rider as one shape whose pieces (wheels, forks, back arm, limbs) each have a matrix. The rider stands over jumps, sits into corners and puts the inside foot out.
- `node tools/bike.mjs` makes `assets/bike.bin` and `assets/lite_bike.bin`. Run it after `tools/parts.mjs` too, because the gloves come from there.
- The track is the course `moto` (Copper Gulch Motocross): the desert land with its own jumps and rollers.
- Headset view: by default the horizon stays level, the bike leans about half as much under you, and you slide across a little to stay over the bars. Settings has 'Tilts with you' for those who want the lean. A fall fades out and puts you back on, without rolling the view. From outside, the rider comes off and tumbles clear of the bike (`toss()` in `js/bikeview.js`).
- Measured in `lite`, both eyes: 88 draws and 228,000 triangles on the start line, 72 to 86 draws and 120,000 to 190,000 triangles while racing.

## Stock cars
- The course `oval` (Kettle Hill Speedway) is a steep banked track with a flat apron, a painted outer wall, catch fence, packed stands and a pit lane. `D.pack` turns on the pack driver in `js/ai.js`: lanes, drafting, and pulling out to pass. `node tools/pack.mjs oval 7 90` runs a field with no graphics and counts hits and lead changes.
- `js/livery.js` paints every car at load: colours, a three-figure number and made-up sponsors. Nothing in it comes from a real team or company. `js/venue.js` has the crowd, fences and live position board. Their shapes come from `tools/venue.mjs` and `tools/crowd.mjs`.
- The cabin (`rdash` in `tools/parts.mjs`) has its own light version in `tools/rdash_lite.bin`, which `tools/lite.mjs` picks up.
- The field is 7 cars in `lite`, 8 on phones and newer headsets, 12 on computers. Measured in `lite`, both eyes: about 180 draws and 330,000 triangles on the start line, 96 to 186 draws and 175,000 to 336,000 triangles while racing.

## Open-wheel
- The course `ring` (Larkmoor Circuit) is about two miles, with curbs, gravel outside the bends, tyre walls and stands on the main straight.
- `tools/open.mjs` sculpts both cars (`merlin`, `tempest`) and their steering wheel. They are our own designs. Run `node tools/lite.mjs` afterwards.
- Grip grows with speed (`df`, `ab` is the share on the front axle). `aid` in `VEH` is the help that stops them spinning; without it they go round when steered with a thumbstick. Players who turn steering help down in Settings get less of it.
- Measured in `lite`, both eyes, 5 cars: 170 draws and 312,000 triangles on the start line, 98 to 182 draws and 200,000 to 332,000 triangles while racing.

## Adding a type
1. Vehicle numbers in `VEH`, a body in `tools/cars.mjs` or `tools/parts.mjs`. 2. A course in `js/courses.js`, then `tools/bake_world.mjs <id>` and `tools/light.py`. 3. Flip `ready` in `js/title.js`.

## Playing with friends (not built)
Physics and race rules have no graphics in them and take plain inputs, so cars from other players can be added to `Race.cars`. It needs a small server, a lobby link, and smoothing for remote cars.

## Tools
`node tools/lap.mjs cape kestrel 2` headless laps. `tools/play.mjs` plays the real game in a test browser and takes pictures. `tools/headset.mjs` runs the game in a pretend Quest 1, 2 or 3 and counts draws and triangles. `tools/lite.mjs` makes the light shapes for the original Quest. They use npm packages: three, meshoptimizer, three-mesh-bvh, @sparticuz/chromium, playwright, iwer.
