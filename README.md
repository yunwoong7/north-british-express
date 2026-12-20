# North British Express

![Made with Astra 6.2](docs/badges/astra.svg) ![Python · bpy](docs/badges/python.svg) ![Blender 5.2 LTS](docs/badges/blender.svg)

**English** · [한국어](docs/README.ko.md) · [日本語](docs/README.ja.md)

A 32-second film of a steam train crossing Scotland’s Forth Bridge, circa 1890. The bridge was built from W. Westhofen’s engineering drawings, and the locomotive’s silhouette was matched to Historic Environment Scotland photograph DP 108475. From the closing of a single hot rivet to a full turn of the driving wheels, all ten shots share one metre-scale scene. Astra 6.2 was used to develop the Blender Python scripts. Cycles rendered the film in 4K.

![North British Express, from the first rivet to the final view of the Forth Bridge.](docs/images/film-preview.webp)

*32-second silent preview.* [Play the film with sound · 720p](film/north-british-express-readme.mp4)

[4K master](film/north-british-express-4k.mp4) · [1080p edition](film/north-british-express-1080p.mp4) · [Open the editable Blender scene](scenes/north-british-express.blend) · [Listen to the stereo mix](film/soundtrack.wav)

## Sources and asset credits

The bridge takes its geometry from W. Westhofen’s *The Forth Bridge* (1890). Figures 89–94 on page 42 show how the steel members meet above a granite pier. On page 61, figures 155–156 show the timber sleeper, the joint plate beneath the rail and the hollow rail section visible in the wheel shot. For the locomotive, Historic Environment Scotland’s three-quarter photograph DP 108475 guided the curved cab entrance, the line over the driving wheels and the flared smokebox base. The livery is an interpretation of a monochrome print. [Bridge drawings](docs/production/credits.md#drawings-used-in-the-model) · [Locomotive archive photograph](https://blog.historicenvironment.scot/2017/05/six-fun-facts-forth-bridge/) · General arrangement, Plate III ([left](https://en.wikisource.org/wiki/Page:Forth_Bridge_%281890%29.djvu/86) · [right](https://en.wikisource.org/wiki/Page:Forth_Bridge_%281890%29.djvu/87))

| 1890 engineering drawing · p. 42 | Film frame 645 · 26.83 s |
| --- | --- |
| [![Westhofen, page 42: plan and sections at the tower foot](docs/images/westhofen-bedplates.png)](docs/images/westhofen-bedplates.png) | [![The modelled tower foot resting on its granite pier at frame 645](docs/images/pier-bearing.jpg)](docs/images/pier-bearing.jpg) |

- **Landscape.** © OpenStreetMap contributors supplied the shoreline and land cover (ODbL), and Mapzen Terrain Tiles supplied the elevation. The data follow the modern estuary; the waterfront buildings and shelter belts were reconstructed for the film. [OSM attribution](https://www.openstreetmap.org/copyright) · [Terrain data](https://registry.opendata.aws/terrain-tiles/)
- **Surfaces and light.** Poly Haven’s *Rusty Metal* supplies the close-up iron texture, *Rock Face 03* the island rock, and *Kloppenheim 06 (Pure Sky)* the sky and its reflections. All three are CC0. [Scan and HDRI credits](docs/production/credits.md#scanned-materials-and-sky)
- **Crew.** The crew heads use adapted geometry from MakeHuman Community’s CC0 HM08 mesh. Caps, work clothes and the poses at the firedoor were made for the scene. [HM08 source mesh](https://github.com/makehumancommunity/makehuman/blob/master/makehuman/data/3dobjs/base.obj)
- **Sound.** Joseph Sardin recorded a steam train from its first carriage in Martel, France. The mix uses an excerpt of his CC0 *Steam Locomotive #2*, with whistles, shovel strokes and exhaust beats timed to the animation. [Original recording](https://bigsoundbank.com/steam-locomotive-2-s3018.html)

[Full source list, drawing scans, authors and licences](docs/production/credits.md)

## How the detail was made

1. **Build from dimensions.** The 1890 engineering account gives the cantilever arms as 680 feet long and the connecting girders as 350 feet. The bridge script converts these lengths to metres, then lays out the tubular compression members, latticework and granite supports. Each erection stage has its own visibility keys. [Bridge construction](src/forth/structure.py)
2. **Fit the locomotive’s outline to a photograph.** A three-quarter view of the first model revealed a long, flat cab roof and a gap between the two driving-wheel covers. The revised cab has a shorter rolled roof and a curved entrance. A continuous side plate follows the tops of the wheels. [Locomotive profile](src/train/archive_profile.py)
3. **Give wear a place to start.** On the boiler, soot collects along the crown, mineral streaks run down from bands and valve seats, and the accessible sides retain patches of polished paint. The masks wrap around the cylinder and move with it. Separate materials give the smokebox, running tyres and oiled rods different reflections. [Boiler and metal finishes](src/train/patina.py)
4. **Animate the parts that touch.** A 0.48 m advance per frame turns the 0.965 m driving wheels by about 0.497 radians. That angle also positions the crankpins and coupling rods. At 24 fps the four exhaust beats per revolution produce about 7.60 beats per second in the steam and sound. [Motion and cameras](src/photography.py) · [Steam and footplate](src/train/life.py)
5. **Check the view from inside the model.** The coach glass sits about 11 cm behind the outer sash, so the angle of the camera changes how much of the blinds and compartment can be seen. At wheel height a fence blocked the coupling rod. Moving the camera inside the fence opened the view of the crankpin and its oil cup. [Coach construction](src/train/coaches.py) · [Production workflow and frame captures](docs/production/workflow.md)

![Two renders with the same camera and light. The locomotive on the right has a reshaped cab, a flared smokebox base and differently weathered metal surfaces. The lower row enlarges the front of the engine.](docs/images/locomotive-comparison.jpg)

*Frame 172 of the base scene, before and after the locomotive rebuild. Camera, lighting, shutter and exposure are fixed in both renders. The released film uses a different train speed and camera path.* [Reproduce the comparison](scripts/compare.py)

## Watch by shot

Frame numbers start at 1 and include both endpoints. Scrub to a first frame in the Blender timeline to switch to its camera.

| Frames | The two cuts |
| --- | --- |
| 1–56 / 57–144 | The hydraulic snap presses a rivet head / the cantilevers grow out over the water. |
| 145–230 / 231–332 | The train approaches a portal / a tracking camera comes alongside the smokebox. |
| 333–410 / 411–476 | The rod revolves with the two driving axles / the fireman works beside the gauges and firedoor. |
| 477–572 / 573–616 | The train passes through the lattice / a view from below gives the coaches scale. |
| 617–666 / 667–768 | The steel tower meets its granite pier / the camera pulls back across the estuary. |

## Open or rebuild

Fetch the binary assets with Git LFS from the repository root.

```sh
git lfs pull
```

Open [the finished scene](scenes/north-british-express.blend) in Blender 5.2 to inspect materials, move a camera or render a still. The images used by the scene are packed into the file. To regenerate both scenes, render the film and assemble a new master, use Blender 5.2, Python with NumPy and Pillow, and FFmpeg with ffprobe on your path.

```sh
blender -b --python-exit-code 1 -P scripts/build_base.py
blender -b --python-exit-code 1 -P scripts/build_scene.py
python scripts/render_film.py build/segments --width 3840 --height 2160
python scripts/build_sound.py build/soundtrack.wav
python scripts/assemble.py build/segments build/north-british-express.mp4 --audio build/soundtrack.wav
```

The first two commands regenerate the packed scenes. Start at the render command to use the supplied final scene. The repository includes the terrain survey used for this film. Regenerating it from the map services also requires SciPy and mapbox-vector-tile. [Repository layout and reuse notes](docs/production/workflow.md#reusing-the-scene)

## Render record

Blender MCP distributed the Cycles renders across AWS GPU workers. The master contains seven opening segments from the first batch and 29 segments from the revised train batch. The latter covered 624 frames and took **27 min 5 s** from submission to the last result in storage. **47 min 52 s** elapsed between the first submission and the final result across both batches, including the intervening revision. Grading, title compositing, mixing the finished soundtrack into the film and encoding the 4K master took **3 min 3 s**. Both the 4K master and its 1080p downsample decoded as 768 frames at 24 fps with 32 seconds of 48 kHz stereo audio. [Production measurements](docs/production/performance.json)
