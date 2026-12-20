# Making North British Express

[Film and rebuild commands](../../README.md) · [Sources and asset credits](credits.md) · [Render measurements](performance.json)

The camera moves from a 28.575 mm rivet to the driving wheels of a train travelling at 11.52 m/s, then pulls back to show three towers across the Forth. Everything is modelled in metres. The central tower at Inchgarvie marks the origin, and positive X follows the railway towards Fife. High water is at Z = 0, the railheads at Z = 48 m, and the two track centres at Y = −2.1 and +2.1 m. A wheel, the rail it runs on and the pier beneath it all stay in register when the camera moves. [Base scene](../../scenes/forth-bridge-base.blend) · [Shooting scene](../../scenes/north-british-express.blend)

## 1. Turn the drawings into an erection sequence

Westhofen’s drawings distinguish the wider central tower from its two neighbours. The generator starts at each tower foot, inclines the columns inwards, and builds the six panels of each cantilever arm out towards the suspended span. At each panel joint the tubular lower chord changes direction. Against the sky, its solid outline is easy to distinguish from the open lattice of the upper chord. Intermediate panel positions and elevations are interpolated from the recorded profile. [Structural geometry](../../src/forth/structure.py) · [Engineering references](credits.md#historical-records)

Each construction stage has its own group of meshes. In frames 57–144 the towers rise first, followed by paired panels growing out from each tower. The suspended sections close the remaining gap. A section of track and its fastenings take their visibility keys from the steelwork beneath them, so they appear together. The sequence condenses the documented order of construction into 88 frames. Individual working days and structural stresses lie outside the model.

![Three frames from the same side-view shot show the towers, the cantilevers extending towards one another, and the completed connecting span.](../images/bridge-assembly.jpg)

*Frames 82, 116 and 144, left to right. The camera moves slightly during this shot. Follow the open gap between the two arms.*

## 2. Model the surfaces that meet

In the opening close-up, the changing outline of the hot metal is visible against the plate. The mesh has a circular bore, with a short length of shank protruding through it. A Blender shape key shortens and widens the exposed shank into a dome as the hydraulic tool presses along its axis. Contact comes at about frame 16. The head is fully formed at frame 32. The tool holds through frame 36 and then withdraws. [Rivet, splice and tool](../../src/forth/rivet.py)

The iron shader blends flat patches of a metal scan into a surface texture. The heat stain follows the bore. As the head cools, the glow falls and patches of dark oxide show through. Small flakes of scale detach as separate meshes. The soundtrack places a metal contact at the frame when the tool seats.

At the central tower, a stack of plates, a ribbed housing and four rows of twelve holding-down bolts connect the steelwork to the granite. Each course of stone has a distinct profile. Elevation controls the colour and roughness of the wet band around the pier, while a noise texture breaks up its upper edge. At rail level, screws secure the hollow rail sections to longitudinal teak sleepers, and horizontal plates join the rails from below. Small cinders lie in the gaps between the steel troughs. [Bearings, rail section and masonry](../../src/forth/ironwork.py)

![Red tubular members delivering their load into a steel bearing above courses of granite, with a darker band at water level.](../images/pier-bearing.jpg)

*Frame 645. Follow the angled tube down to the bearing plates, then to the dressed stone at the top of the pier.*

## 3. Match the engine’s profile before painting it

To compare the engine with Historic Environment Scotland photograph DP 108475, the model was lit like an overcast yard and rendered in isolation. The wheels’ contact with the rails, the wheel centres, the buffers and the smokebox gave landmarks for an approximate camera match. In that view the cab canopy projected too far and two high, separate wheel covers left too much boiler exposed. The revised cab has a shorter, rounded roof and a curved entrance. A continuous plate runs over the drivers, and the base of the smokebox flares out to meet the running plate. [Profile construction](../../src/train/archive_profile.py) · [Front fittings and motion work](../../src/train/engine.py) · [Archive photograph](credits.md#historical-records)

A single monochrome photograph gives a strong check on the outline from this angle. It leaves the paint colour unresolved and allows more than one combination of camera position and wheelbase. The bronze-green livery, lamp arrangement and four-coach train are choices made for the film.

The before-and-after plate uses the original tracking camera at frame 172. Lens, camera position, shutter, exposure and lights stay fixed while the engine changes. The lower panels enlarge the same area in each render. Look at where the smokebox meets the footplate, then at how the sky reflects in the painted boiler. [Fixed-camera comparison](../images/locomotive-comparison.jpg) · [Comparison script](../../scripts/compare.py)

## 4. Weather the boiler and polish the wheel treads

The boiler is unwrapped lengthwise and around its circumference. A seeded NumPy generator writes three masks into a 1536 × 1024 texture in those coordinates. Red marks carbon deposits along the crown and underside. Green locates mineral streaks and oxide at jacket bands and fittings. Blue sets surface roughness. The soot mask also suppresses the varnish’s clearcoat reflection. Where the sides can be wiped by hand, the deposit thins. Because the texture moves with the engine, each streak stays beneath the fitting where it began. [UV generation, mask and shader](../../src/train/patina.py)

Reflections pick out different surfaces as the camera travels. Only a narrow strip of tyre tread is polished by contact with the rail. A dished door and curved hinge straps give the smokebox a highlight around its rim. On the coupling rod, the flute, shoulders and oil cup catch the light in turn. Farther back, each coach window has stepped woodwork and a pane 10.7 cm behind the outer moulding. Seen at an angle, the frame conceals part of the blind or partition inside. [Engine hardware](../../src/train/engine.py) · [Coach glazing and interiors](../../src/train/coaches.py)

## 5. Drive the train, steam and sound from the same motion

The engine advances 0.48 m per frame. Dividing that distance by the driving-wheel radius of 0.965 m gives an angular step of about 0.497 radians, or 1.90 revolutions per second at 24 fps. On each side, the crankpins on the two driving wheels share an angle, so the ends of the coupling rod stay on their pins. The cranks on the opposite side are a quarter turn out of phase. Four exhaust beats per revolution give the plume and its sound a cadence of about 7.60 Hz. [Motion and retiming](../../src/photography.py) · [Wheel construction](../../src/train/railway.py)

![Close view along the engine side, showing a driving-wheel crankpin, the coupling rod and the supports of the bridge passing alongside.](../images/driving-wheels.jpg)

*Frame 376. The 27 mm tracking camera sits inside the wind fence. A shutter interval of 0.36 frame softens the turning wheel and the passing posts.*

Chimney exhaust starts as a narrow volume at the rim, rises and spreads downstream. Moving noise at several scales breaks its edges into wisps, while absorption darkens the coal smoke near the outlet. The white puffs low down by the wheels come from a separate volume at the cylinder drain cocks. The valve cues run from frames 250–274 and 351–378. The whistle has a third source with its own release times. The three volumes are procedural and their release times can be edited directly. [Volume fields and valve events](../../src/train/life.py)

On the boiler backhead, the gauge needles sit in front of enamel dials and the water-level glass stands proud of its fittings. A narrow opening in the firedoor shows glowing coal. A warm light just inside the cab carries its glow onto the hands and pipework. A hollow in the tender marks the reach of the shovel, surrounded by fine coal and larger fractured pieces. The crew’s faces derive from the MakeHuman HM08 mesh. Clothing, hand poses and controls were built for the scene. [Cab, crew and tender](../../src/train/life.py) · [Asset credits](credits.md#crew-and-sound)

![The camera looks into the cab from the tender, past the fireman’s shovel to the pressure gauges, water glass and glowing firedoor.](../images/footplate.jpg)

*Frame 447. Moving the camera towards the backhead brings the hand, shovel and heat source into the same shot.*

## 6. Place the cameras and listen from their positions

Mapzen elevation tiles establish the relief of the two shores. OpenStreetMap water polygons define the shoreline and Inchgarvie island. The terrain builder filters isolated height spikes and blends finer sampling around the bridge into coarser distant ground. Distance from the shore and a land-cover mask guide the placement of trees and fields. The HDR sky supplies cloud and reflections, a separate sun casts low shadows, and moving ripples break up the red steel reflected in the water. The buildings, planting and weather interpret the setting around 1890 using modern geographic data. [Estuary](../../src/forth/estuary.py) · [Landscape detail](../../src/forth/landscape.py) · [Survey inputs](credits.md#landscape-data)

The approach is filmed from near a portal. The tracking shot that follows fixes the camera’s position relative to the moving locomotive. In an early pass, a diagonal girder briefly crossed the whole smokebox. To check the revised path, the scene checker casts rays from the camera to eight engine landmarks on each of frames 231–332. All eight sight lines cleared the bridge steelwork in all 102 frames. The wheel close-up had a horizontal member of the wind fence across its centre. Moving the camera just inside the fence exposed the connecting hardware along the wheel face. [Cameras](../../src/photography.py) · [Visibility results](performance.json)

Run the scene checker on the packed file to repeat the sight-line test, check the ten camera cuts and confirm that the scene images are packed. [Scene checker](../../scripts/check_scene.py)

```sh
blender -b scenes/north-british-express.blend --python-exit-code 1 -P scripts/check_scene.py
```

A recording from the first carriage of a steam train in Martel supplies the irregular rumble of the running gear. Synthesized exhaust pulses, rod noise and rail joints follow the model’s speed. The whistle and drain cocks sound as their vapour appears. Inside the cab the mix picks out the shovel scraping and striking coal. In the final view the train falls away and the water becomes audible again. [Opening foley generator](../../src/post/opening.py) · [Sound assembly](../../scripts/build_sound.py) · [Recording and licence](credits.md#crew-and-sound)

![The three cantilever towers recede across the Firth of Forth, seen over the water behind the final title.](../images/estuary.jpg)

*Frame 747. From across the water, all three towers are visible and the nearer one rises above the far shoreline.*

## 7. Render, assemble and check the complete film

Blender MCP sent the packed scene to headless Cycles workers on AWS. Each worker rendered a frame range within a single camera shot. Once the segments had finished, their frame numbers established the edit order. The delivered frames ran on NVIDIA A10G GPUs using OptiX, adaptive sampling (minimum 12 samples, maximum 96, noise threshold 0.031) and denoising. The local renderer has its own per-shot settings and reuses completed segments when their signature, frame count, dimensions and rate still match. [Render worker](../../scripts/render_worker.py) · [Local render](../../scripts/render_film.py)

| Measurement | Recorded result | Scope |
| --- | ---: | --- |
| Revised train batch | 27 min 5 s | Submission to the last stored result for frames 145–768, rendered as 29 segments. |
| Both batches | 47 min 52 s | First submission to the last accepted result, including the intervening model revision. The master also uses seven opening segments covering frames 1–144. |
| 4K master assembly | 3 min 3 s | Colour grade, end title, audio mux and video encoding after render. |
| Delivered picture and sound | 768 frames and 1,536,000 samples per channel | 32 seconds at 24 fps and 48 kHz stereo. |

FFmpeg graded the rendered frames, added the end title and muxed the stereo mix into an H.264 master with AAC audio and BT.709 colour metadata. The 1080p edition uses a downsample of that master and retains its audio stream. Both files decoded to the end, with picture timestamps spaced exactly 1/24 s apart and 1,536,000 audio samples per channel. The checks found no blank or repeated frames. The delivered AAC measured −18.56 LUFS integrated. The render record reports wall time separately from the sum of worker time. [Assembly](../../scripts/assemble.py) · [Detailed measurements](performance.json)

## Reusing the scene

| To change | Starting point | Check afterwards |
| --- | --- | --- |
| Span or tower dimensions | [Bridge structure](../../src/forth/structure.py) and [ironwork](../../src/forth/ironwork.py) | Match the railhead height, the bearing footprints and the visibility keys for each affected construction stage. |
| A different locomotive | [Base railway](../../src/train/railway.py), [hardware](../../src/train/engine.py) and [profile](../../src/train/archive_profile.py) | Fit crankpins, connecting rods and splashers to the new wheels. Recheck clearance and the camera sight lines. |
| Speed | [Train and camera timing](../../src/photography.py), [steam](../../src/train/life.py) and [sound](../../scripts/build_sound.py) | Update travel per frame, driver radius, exhaust cadence and cue frames together. |
| A different estuary | [Terrain inputs](../../assets/terrain/), [survey builder](../../scripts/build_survey.py) and [landscape](../../src/forth/landscape.py) | Align the origin, bridge axis, water level and land mask before placing the buildings or lights. |
| Shot order or duration | [Photography](../../src/photography.py), [render ranges](../../scripts/render_film.py) and [assembly](../../scripts/assemble.py) | Match the render ranges, soundtrack length, end-title timing and expected frame count. |

The packed scenes live in `scenes/`. Source geometry and materials are in `src/forth/` and `src/train/`, post-production helpers in `src/post/`, entry points in `scripts/` and external inputs in `assets/`. The viewing files in `film/` and gallery images in `docs/images/` come from the finished edit. [Rebuild commands](../../README.md#open-or-rebuild)
