# Making North British Express

[Film and rebuild commands](../../README.md) · [Sources and asset credits](credits.md) · [Render measurements](performance.json)

The sequence spans a 28.575 mm rivet, a locomotive crossing the frame at 11.52 m/s and three towers spread across an estuary. All three scales share one Blender coordinate system. The origin is the central Inchgarvie tower. Positive X runs along the railway towards Fife, Z = 0 is the high-water datum and Z = 48 m is the railhead. The two track centres are at Y = −2.1 and +2.1 m. Those coordinates let a camera move from a wheel to its rail and then to the pier underneath without moving the bridge between shots. [Base scene](../../scenes/forth-bridge-base.blend) · [Shooting scene](../../scenes/north-british-express.blend)

## 1. Turn the drawings into an erection sequence

The bridge generator starts with Westhofen’s 1890 dimensions, including the different widths of the central and outer towers. It places the tower feet first, then the battered columns, six panels of each cantilever arm, suspended spans and continuous railway. The lower chord changes direction at the panel joints. The upper chord is built from lattice members. The resulting member profiles explain why some parts of a tower read as solid strokes against the sky and others let light through. Intermediate panel positions and elevations are interpolated from the recorded form. [Structural geometry](../../src/forth/structure.py) · [Engineering references](credits.md#historical-records)

Grouping the meshes by erection stage also supplies the editing units. In frames 57–144, keyed groups reveal the towers, then paired cantilever panels working outwards, then the suspended sections meeting in the gap. The refined lengths of track inherit their host section’s erection frame. Otherwise the fastenings would hang in mid-air before the steel supporting them had appeared. The order is a compressed visual account of construction. The animation does not calculate stresses or reproduce individual working days.

![Three frames from the same side-view shot show the towers, the cantilevers extending towards one another, and the completed connecting span.](../images/bridge-assembly.jpg)

*Frames 82, 116 and 144, left to right. The camera moves slightly during this shot. Follow the open gap between the two arms.*

## 2. Model the surfaces that meet

At the opening camera distance the silhouette of a rivet head is more conspicuous than a texture. The plate mesh has a circular bore, and the rivet begins as a projecting shank. A Blender shape key interpolates between that shank and the wider, shorter, domed head. The hydraulic snap moves on the shank axis and comes into contact at about frame 16. The head reaches its final profile at frame 32. The tool holds through frame 36, then withdraws to reveal it. [Rivet, splice and tool](../../src/forth/rivet.py)

The iron shader samples flat regions of a scanned metal surface and recombines them into a new texture. Discolouration is centred on the bore. Emission and dark patches of oxide on the rivet change with heat, while separate flakes peel away near the head. Geometry supplies the contact and deformation, the shader supplies the changes in surface finish, and the contact sound is placed at the same frame as the tool.

Farther down the structure, the camera resolves different details. The central tower supports have stacks of bearing plates, a ribbed housing and four rows of twelve holding-down bolts. The granite pier is laid in individual courses. Its shader uses world elevation, broken up near the waterline, to change both hue and roughness in the wet band. The near-track sections use a hollow rail profile, horizontal joint plates below the rails, screws into longitudinal teak and cinders between the troughs. [Bearings, rail section and masonry](../../src/forth/ironwork.py)

![Red tubular members delivering their load into a steel bearing above courses of granite, with a darker band at water level.](../images/pier-bearing.jpg)

*Frame 645. The top of the granite, the plates and the feet of the tower are separately modelled surfaces.*

## 3. Match the engine’s profile before painting it

The profile study used Historic Environment Scotland photograph DP 108475 to check the engine from a similar three-quarter angle. For the profile study the scene was rendered under neutral light with the bridge, coaches and steam taken out of view. The contact points at the rails, wheel centres, buffers and smokebox guided the approximate camera fit. This exposed a long, flat canopy and a gap between two isolated wheel covers. A shorter rolled roof, a curved opening in the cab side and a continuous plate over the drivers brought the silhouette closer to the print. The revised smokebox flares at its base into the running plate. [Profile construction](../../src/train/archive_profile.py) · [Front fittings and motion work](../../src/train/engine.py) · [Archive photograph](credits.md#historical-records)

The source is a monochrome photograph from one viewpoint. The camera fit constrains proportions in projection. The bronze-green livery, exact wheelbase, lamp arrangement and the four-coach consist remain interpretations. The photograph is used as a reference for modelling. All the illustrations on this page come from the project’s own renders.

A second comparison isolates the engine changes under the lighting used for its original tracking shot. Both images use frame 172 from the base scene with the same lens, camera transform, shutter and exposure. The lower pair shows the same crop from each image. Read the edge of the cab and the base of the smokebox before looking at the surface colour. [Fixed-camera comparison](../images/locomotive-comparison.jpg) · [Comparison script](../../scripts/compare.py)

## 4. Make the metal record where it has been used

The boiler has cylindrical UV coordinates running along its length and around its circumference. A seeded NumPy generator paints a 1536 × 1024 data texture in that space. Its red channel drives carbon deposits along the crown and below the jacket, green carries mineral and oxide traces from bands and fittings, and blue controls roughness. Wiped areas reduce the deposit mask where the sides can be reached. The same mask reduces clearcoat where soot sits on top of the varnish. As the locomotive moves, the streaks stay attached to the valve seats that caused them. [UV generation, mask and shader](../../src/train/patina.py)

The smokebox door, tyres and rods need different cues. A narrow contact strip on the tyre catches the sky as it turns. The connecting rod has an inset flute, bearing shoulders, nuts and an oil cup that pick up individual highlights. A dished smokebox door and curved hinge straps catch light at their edges. On the coaches, stepped woodwork frames an opening. Behind it sit the glass and then a seat, partition or blind. The 10.7 cm recess becomes visible as the train runs past at an oblique angle. [Engine hardware](../../src/train/engine.py) · [Coach glazing and interiors](../../src/train/coaches.py)

## 5. Drive the train, steam and sound from the same motion

The released scene advances the locomotive 0.48 m per frame. For a driving wheel of radius 0.965 m, rotation follows distance travelled divided by radius. Thus the drivers turn roughly 1.90 times per second. Both crankpins and the coupling rod follow the same phase, with the opposite side a quarter turn out. Four exhaust beats per revolution give a pulse rate near 7.60 Hz. The rod stays seated on the pins through a complete turn. [Motion and retiming](../../src/photography.py) · [Wheel construction](../../src/train/railway.py)

![Close view along the engine side, showing a driving-wheel crankpin, the coupling rod and the supports of the bridge passing alongside.](../images/driving-wheels.jpg)

*Frame 376. The 27 mm tracking camera sits inside the wind fence. A shutter interval of 0.36 frame softens the turning wheel and the passing posts.*

The chimney exhaust uses an animated volume. A concentrated outlet widens and rises behind the chimney. Several scales of moving noise break up the outside of the plume, and separate absorption darkens the soot near the outlet. Short cylinder-cock releases appear down by the wheels at frames 250–274 and 351–378. Whistle vapour has its own source and timing. These effects are procedurally animated. They can be retimed without rebaking a fluid simulation. [Volume fields and valve events](../../src/train/life.py)

In the cab, the water glass, enamel gauge faces, pointers and firedoor have depth. The open slit and coal bed supply a warm light on the fireman’s hands and nearby pipework. The tender contains graded fragments and fine coal surrounding a hollow where the shovel reaches. Crew faces use a portion of the MakeHuman HM08 head mesh. Clothing, controls and the work poses were built for this scene. [Cab, crew and tender](../../src/train/life.py) · [Asset credits](credits.md#crew-and-sound)

![The camera looks into the cab from the tender, past the fireman’s shovel to the pressure gauges, water glass and glowing firedoor.](../images/footplate.jpg)

*Frame 447. Moving the camera towards the backhead brings the hand, shovel and heat source into the same shot.*

## 6. Place the cameras and listen from their positions

Mapzen elevation tiles and OpenStreetMap water polygons locate the shores and Inchgarvie island. The terrain build rejects isolated elevation spikes before blending the high-resolution centre into the more distant ground. Field boundaries, clustered trees and waterfront buildings follow the land mask. Signed distance to the shoreline keeps trees out of the water. An HDR sky lights the estuary, a separate sun sets the raking angle, and a moving ripple material disturbs the reflection of the red steel. The settlement and weather are staged using modern geographic data. [Estuary](../../src/forth/estuary.py) · [Landscape detail](../../src/forth/landscape.py) · [Survey inputs](credits.md#landscape-data)

The approach camera stays near a portal while the train comes towards it. The next cameras travel in locomotive-local space. In early renders a diagonal tower member briefly covered the entire smokebox. To test the corrected path, rays were cast from the tracking camera to eight landmarks on the engine for every frame from 231 through 332. All eight remained visible through the bridge on all 102 frames. A separate low-angle framing test moved the wheel camera inside the fence to clear the rod. [Cameras](../../src/photography.py) · [Visibility results](performance.json)

To run the visibility check on a local checkout, use the supplied scene checker. It also checks the ten camera cuts and the packed images. [Scene checker](../../scripts/check_scene.py)

```sh
blender -b scenes/north-british-express.blend --python-exit-code 1 -P scripts/check_scene.py
```

The running sound combines a recording made from the first carriage of a train in Martel with synthesized exhaust, rod noise, rail joints, whistle and cylinder drains. The cab cut adds the shovel and fire. The wheel cut brings the engine close in the mix. As the last camera pulls away across the water, the train recedes into the estuary ambience. Whistle and drain sounds start on the frames where the matching vapour appears. [Opening foley generator](../../src/post/opening.py) · [Sound assembly](../../scripts/build_sound.py) · [Recording and licence](credits.md#crew-and-sound)

![The three cantilever towers recede across the Firth of Forth, seen over the water behind the final title.](../images/estuary.jpg)

*Frame 747. Distance, landscape and reflections make the last shot readable at a much larger scale than the opening rivet.*

## 7. Render, assemble and check the complete film

Blender MCP ran headless Cycles workers on AWS. Each worker received the packed scene and a frame range wholly inside one cut, so segments could render independently and later be ordered by frame number. The delivered segments ran on NVIDIA A10G GPUs with OptiX, a maximum of 96 samples per pixel, at least 12 adaptive samples, a 0.031 noise threshold and denoising. The local render script offers a separate per-cut preset and can resume at a completed cut whose signature and video properties match. [Render worker](../../scripts/render_worker.py) · [Local render](../../scripts/render_film.py)

| Measurement | Recorded result | Scope |
| --- | ---: | --- |
| Revised train batch | 27 min 5 s | Submission to the last stored result for frames 145–768, rendered as 29 segments. |
| Both batches | 47 min 52 s | First submission to the last accepted result, including the intervening model revision. The master also uses seven opening segments covering frames 1–144. |
| 4K master assembly | 3 min 3 s | Colour grade, end title, audio mux and video encoding after render. |
| Delivered picture and sound | 768 frames and 1,536,000 samples per channel | 32 seconds at 24 fps and 48 kHz stereo. |

FFmpeg applies the final grade, adds the end title and encodes an H.264 master with AAC audio and BT.709 colour metadata. The 1080p edition was downsampled from the finished master and uses its AAC stream. Validation decoded both editions, checked every frame timestamp at 1/24-second intervals, checked for blank or duplicate frames and decoded both audio channels to the end. The delivered AAC measured −18.56 LUFS integrated. The production record distinguishes elapsed time from the sum of work on parallel machines. [Assembly](../../scripts/assemble.py) · [Detailed measurements](performance.json)

## Reusing the scene

| To change | Starting point | Check afterwards |
| --- | --- | --- |
| Span or tower dimensions | [Bridge structure](../../src/forth/structure.py) and [ironwork](../../src/forth/ironwork.py) | Match the railhead height, the bearing footprints and the visibility keys for each affected construction stage. |
| A different locomotive | [Base railway](../../src/train/railway.py), [hardware](../../src/train/engine.py) and [profile](../../src/train/archive_profile.py) | Fit crankpins, connecting rods and splashers to the new wheels. Recheck clearance and the camera sight lines. |
| Speed | [Train and camera timing](../../src/photography.py), [steam](../../src/train/life.py) and [sound](../../scripts/build_sound.py) | Update travel per frame, driver radius, exhaust cadence and cue frames together. |
| A different estuary | [Terrain inputs](../../assets/terrain/), [survey builder](../../scripts/build_survey.py) and [landscape](../../src/forth/landscape.py) | Align the origin, bridge axis, water level and land mask before placing the buildings or lights. |
| Shot order or duration | [Photography](../../src/photography.py), [render ranges](../../scripts/render_film.py) and [assembly](../../scripts/assemble.py) | Match the render ranges, soundtrack length, end-title timing and expected frame count. |

The packed scenes live in `scenes/`. Source geometry and materials are in `src/forth/` and `src/train/`, post-production helpers in `src/post/`, entry points in `scripts/` and external inputs in `assets/`. The viewing files in `film/` and gallery images in `docs/images/` come from the finished edit. [Rebuild commands](../../README.md#open-or-rebuild)
