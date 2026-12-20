<p align="center">
  <img src="docs/images/project-mark.svg" alt="The three cantilever towers of the Forth Bridge" width="120">
</p>

<h1 align="center">North British Express</h1>

<p align="center">
  <strong>A 4K short film following a steam train across Scotland’s Forth Bridge, circa 1890.</strong>
</p>

<p align="center">
  <a href="#license"><img src="docs/badges/license.svg" alt="License: MIT / CC BY 4.0"></a>
  <img src="docs/badges/astra.svg" alt="Made with Astra 6.2">
  <img src="docs/badges/python.svg" alt="Python · bpy">
  <img src="docs/badges/blender.svg" alt="Blender 5.2 LTS">
</p>

<p align="center">
  <strong>English</strong> | <a href="docs/README.ko.md">한국어</a> | <a href="docs/README.ja.md">日本語</a>
</p>

<p align="center">
  <a href="#overview">The film</a> |
  <a href="#sources-and-asset-credits">Sources</a> |
  <a href="#building-the-bridge-and-train">Making the film</a> |
  <a href="#shot-guide">Shot guide</a> |
  <a href="#open-or-rebuild">Rebuild</a> |
  <a href="#render-times">Render timings</a> |
  <a href="#license">License</a>
</p>

---

## Overview

A hydraulic press forms the head of a single hot rivet. The bridge takes shape, then a steam train enters the frame. The camera follows its driving wheels and moves inside the cab. W. Westhofen’s engineering drawings and Historic Environment Scotland photograph DP 108475 guided the reconstruction. All ten shots share one Blender scene built to scale. The Python scripts were developed with Astra 6.2, and Cycles rendered the 32-second film.

![North British Express, from the first rivet to the final view of the Forth Bridge.](docs/images/film-preview.webp)

*32-second silent preview.* [Play the film with sound · 720p](film/north-british-express-readme.mp4)

[4K master](film/north-british-express-4k.mp4) · [1080p edition](film/north-british-express-1080p.mp4) · [Open the editable Blender scene](scenes/north-british-express.blend) · [Listen to the stereo mix](film/soundtrack.wav)

## Sources and asset credits

The bridge follows the dimensions in W. Westhofen’s 1890 engineering account, *The Forth Bridge*. Figures 89–94 on page 42 show how the steel members meet above a granite pier. On page 61, figures 155–156 show the hollow rail, the timber sleeper beneath it and the plate that joins two lengths of rail. For the engine, a three-quarter photograph from Historic Environment Scotland (DP 108475) guided the curve of the cab entrance, the wheel covers and the flared base of the smokebox. The paint colours are an interpretation of the monochrome print. [Bridge drawings](docs/production/credits.md#drawings-used-in-the-model) · [Locomotive archive photograph](https://blog.historicenvironment.scot/2017/05/six-fun-facts-forth-bridge/) · General arrangement, Plate III ([left](https://en.wikisource.org/wiki/Page:Forth_Bridge_%281890%29.djvu/86) · [right](https://en.wikisource.org/wiki/Page:Forth_Bridge_%281890%29.djvu/87))

| 1890 engineering drawing · p. 42 | Film frame 645 · 26.83 s |
| --- | --- |
| [![Westhofen’s plan and sections of the tower foot, page 42](docs/images/westhofen-bedplates.png)](docs/images/westhofen-bedplates.png) | [![The modelled tower foot resting on its granite pier at frame 645](docs/images/pier-bearing.jpg)](docs/images/pier-bearing.jpg) |

- **Landscape.** The shoreline and land cover come from © OpenStreetMap contributors (ODbL), and the elevation from Mapzen Terrain Tiles. The scene places period buildings and shelter belts along the modern shore. [OSM attribution](https://www.openstreetmap.org/copyright) · [Terrain data](https://registry.opendata.aws/terrain-tiles/)
- **Surfaces and light.** The rivet close-up uses Poly Haven’s *Rusty Metal* scan. *Rock Face 03* gives the island its rock surface, while the *Kloppenheim 06 (Pure Sky)* HDRI is reflected in the ironwork and water. All three are CC0. [Scan and HDRI credits](docs/production/credits.md#scanned-materials-and-sky)
- **Crew.** The driver and fireman share an adapted head mesh from MakeHuman Community’s CC0 HM08 model. Their caps, work clothes and poses at the firedoor were modelled for this scene. [HM08 source mesh](https://github.com/makehumancommunity/makehuman/blob/master/makehuman/data/3dobjs/base.obj)
- **Sound.** Joseph Sardin recorded the sound of a moving steam train from the first carriage in Martel, France. An excerpt of his CC0 *Steam Locomotive #2* forms the running sound beneath the whistle, shovel strokes and exhaust beats. [Original recording](https://bigsoundbank.com/steam-locomotive-2-s3018.html)

[Full source list, drawing scans, authors and licences](docs/production/credits.md)

## Building the bridge and train

1. **Bridge geometry.** Each cantilever arm extends 680 feet, with a 350-foot girder connecting the opposing tips. The script converts those dimensions to metres, then lays out the steel tubes, lattice members and granite piers. In the construction shot, the arms extend panel by panel before the centre span closes. [Bridge construction](src/forth/structure.py)
2. **Locomotive profile.** Viewed from the angle of the archive photograph, the first model had a cab roof that projected too far and two wheel covers that stood apart. The revised engine has a shorter, rounded roof, a curved cab entrance and a continuous side plate over the driving wheels. [Locomotive profile](src/train/archive_profile.py)
3. **Surface wear.** Soot gathers along the top of the boiler. Water leaves mineral streaks below the bands and valves, while patches of paint stay glossy where a hand can reach. The masks follow the boiler as it moves. On the wheels, only the polished running surface of the tyre catches a narrow reflection. [Boiler and metal finishes](src/train/patina.py)
4. **Wheels and exhaust.** The engine advances 0.48 m per frame. Each driving wheel has a radius of 0.965 m, so it turns about 0.497 radians per frame. Both ends of each coupling rod follow the crankpins. Four exhaust beats per revolution give the chimney plume and soundtrack a pulse of about 7.60 Hz. [Motion and cameras](src/photography.py) · [Steam and footplate](src/train/life.py)
5. **Detail in motion.** The coach windows sit about 11 cm behind the outer frames. As a carriage passes, the near frame gradually conceals the blinds and seats behind it. For the wheel close-up, the camera moved inside the bridge’s wind fence to keep the crankpin and its oil cup in view. [Coach construction](src/train/coaches.py) · [Production workflow and frame captures](docs/production/workflow.md)

![Two renders with the same camera and light. The locomotive on the right has a reshaped cab, a flared smokebox base and differently weathered metal surfaces. The lower row enlarges the front of the engine.](docs/images/locomotive-comparison.jpg)

*Frame 172 of the base scene, before and after the locomotive rebuild. Both images use the same camera, lighting, shutter and exposure. The final film uses a revised train speed and camera path.* [Reproduce the comparison](scripts/compare.py)

## Shot guide

In Blender, jump to the first frame of a shot to see it through its assigned camera. Frame ranges include both endpoints.

| First shot | Next shot |
| --- | --- |
| **1–56** · A hydraulic riveting tool forms the head. | **57–144** · The cantilevers extend out over the water. |
| **145–230** · The engine approaches through a tower portal. | **231–332** · The camera draws level with the smokebox. |
| **333–410** · The coupling rod follows the crankpins on two driving wheels. | **411–476** · The fireman works beside the firedoor. |
| **477–572** · Steam drifts through the tower lattice. | **573–616** · From below the bridge, a line of coaches passes high overhead. |
| **617–666** · The camera descends towards a tower bearing on its granite pier. | **667–768** · The view opens out across all three towers. |

## Open or rebuild

Fetch the binary assets with Git LFS from the repository root.

```sh
git lfs pull
```

Open [the finished scene](scenes/north-british-express.blend) in Blender 5.2 to inspect the materials, move a camera or render a still. The file includes its textures. To rebuild the film from the scripts, install NumPy and Pillow for Python and make sure `blender`, `ffmpeg` and `ffprobe` are on your path.

```sh
blender -b --python-exit-code 1 -P scripts/build_base.py
blender -b --python-exit-code 1 -P scripts/build_scene.py
python scripts/render_film.py build/segments --width 3840 --height 2160
python scripts/build_sound.py build/soundtrack.wav
python scripts/assemble.py build/segments build/north-british-express.mp4 --audio build/soundtrack.wav
```

The first two commands rebuild the base and shooting scenes. If you are rendering from the supplied scene, start with `render_film.py`. The terrain survey is included. To fetch and process the map tiles again, install SciPy and mapbox-vector-tile as well. [Repository layout and reuse notes](docs/production/workflow.md#reusing-the-scene)

## Render times

Blender MCP sent the scene to AWS GPU workers in cut-aligned segments. Seven segments cover the opening 144 frames. The other 29 cover the final locomotive revision, frames 145–768. That batch took **27 min 5 s** from submission until its last result reached storage. Across both batches, **47 min 52 s** elapsed from the first submission to the last accepted result, including the model revision. Grading, adding the title and soundtrack, and encoding the 4K master took a further **3 min 3 s**. The 4K and 1080p files each decoded to 768 frames at 24 fps and 32 seconds of 48 kHz stereo audio. [Production measurements](docs/production/performance.json)

## License

The original Python code in `scripts/` and `src/` is available under the **MIT License**. You may use, modify and redistribute it, including commercially. Keep the copyright and permission notice with copies or substantial portions of the code. [MIT license text](LICENSE)

The project’s original film, renders, documentation, sound mix and original work in the Blender scenes are available under **Creative Commons Attribution 4.0 International (CC BY 4.0)**. You may share, adapt and use them commercially. Credit the North British Express contributors, link to the licence and indicate any changes you make. [CC BY 4.0 terms](LICENSES/CC-BY-4.0.txt)

Third-party materials, including those packed into the scenes, retain their own terms. Keep the relevant source credits with your copy. The OpenStreetMap-derived shoreline and land-cover data use ODbL 1.0. [Third-party sources and terms](docs/production/credits.md)
