# Sources and asset credits

[Film](../../README.md) · [Production workflow](workflow.md) · [Project licensing](../../README.md#license)

## Historical records

**The Forth Bridge.** W. Westhofen’s 1890 engineering account records the bridge dimensions, the profiles of its steel members, the order of construction and the methods used to drive the rivets. The chapters on the railway track, bedplates and circular piers informed the close-ups. Distances in the model are in metres. Intermediate panel heights were interpolated, and the construction sequence was condensed for the film. [General description](https://en.wikisource.org/wiki/The_Forth_Bridge/General_Description_of_the_Structure) · [Cantilever members](https://en.wikisource.org/wiki/The_Forth_Bridge/The_Members_forming_the_Cantilevers) · [Construction sequence](https://en.wikisource.org/wiki/The_Forth_Bridge/Building_out_of_the_Cantilevers) · [Rivetting](https://en.wikisource.org/wiki/The_Forth_Bridge/Rivetting) · [Permanent way](https://en.wikisource.org/wiki/The_Forth_Bridge/The_Permanent_Way) · [Bedplates](https://en.wikisource.org/wiki/The_Forth_Bridge/Bedplates) · [Circular granite piers](https://en.wikisource.org/wiki/The_Forth_Bridge/The_Circular_Granite_Piers)

**Locomotive photograph.** Historic Environment Scotland holds the three-quarter photograph of a North British Railway locomotive used for the profile study (DP 108475, circa 1890). Its outline guided the shape of the cab entrance, wheel covers, smokebox and fittings. The print is monochrome. The engine colour, lamp arrangement, four-coach consist and speed are interpretations. The link leads to the archive photograph. The locomotive images in this repository are renders of the model. [Photograph and collection caption](https://blog.historicenvironment.scot/2017/05/six-fun-facts-forth-bridge/)

## Drawings used in the model

Westhofen gives two measurements that determine where the main spans meet. Each cantilever arm extends 680 feet, and a 350-foot suspended span links the opposing arms. Plate III gives the overall elevation and plan. The structure generator uses those lengths and the chapter on the cantilever members to lay out the principal joints, then interpolates the intermediate panel positions. [Plate III, general elevation and plan, left half](https://en.wikisource.org/wiki/Page:Forth_Bridge_%281890%29.djvu/86) · [Plate III, right half](https://en.wikisource.org/wiki/Page:Forth_Bridge_%281890%29.djvu/87) · [Book and list of plates](https://en.wikisource.org/wiki/The_Forth_Bridge) · [Bridge generator](../../src/forth/structure.py)

**Tower foot and bearing.** On page 42, figures 89–94 show a tower foot from the side, in section and in plan. Together the views explain how several large members meet above one support. The *Bedplates* chapter describes the layers of plate and specifies 48 holes for holding-down bolts. In frame 645 the ribs, plate edges and bolt heads are visible above the granite. [1890 drawing, page 42](https://commons.wikimedia.org/wiki/File:Forth_Bridge_%281890%29_Figs._89_to_93,_Page_42.png) · [Bedplates chapter](https://en.wikisource.org/wiki/The_Forth_Bridge/Bedplates) · [Rendered frame](../images/pier-bearing.jpg)

![Westhofen, page 42. Sections, plan and side view of the steel members meeting at the tower foot, figures 89–94 as printed.](../images/westhofen-bedplates.png)

**Rail and fastenings.** On page 61, figure 155 shows the longitudinal teak sleeper inside its trough, with the fishplate below the rail joint. Figure 156 gives an enlarged cross-section of the hollow rail. Both details are modelled in the section of track beside the driving wheels. [1890 drawing, page 61](https://commons.wikimedia.org/wiki/File:Forth_Bridge_%281890%29_Figs._155_and_156,_Page_61.png) · [Permanent way chapter](https://en.wikisource.org/wiki/The_Forth_Bridge/The_Permanent_Way) · [Rail and bearing geometry](../../src/forth/ironwork.py)

![Westhofen, page 61. Figure 155 shows the track assembly across the trough. Figure 156 enlarges the rail section.](../images/westhofen-rail-section.png)

Wikimedia Commons credits both engineering illustrations to Westhofen and identifies the scans as public domain.

## Landscape data

**© OpenStreetMap contributors.** The terrain builder uses OSM water polygons and land cover from OpenFreeMap and OpenMapTiles. OSM way 319902276 supplies the outline of Inchgarvie. The OSM-derived shoreline and land-cover data in the terrain survey are available under the Open Database License 1.0. The film credits OpenStreetMap contributors in the closing shot. [OSM attribution and licence](https://www.openstreetmap.org/copyright) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) · [Inchgarvie outline](https://www.openstreetmap.org/way/319902276) · [OpenFreeMap](https://openfreemap.org/) · [OpenMapTiles](https://openmaptiles.org/) · [Survey data](../../assets/terrain/estuary-survey.npz)

**Mapzen Terrain Tiles.** The survey combines modern elevation tiles in Terrarium format at zoom levels 11 and 13. The source metadata for this area lists the European Union’s Copernicus EU-DEM, the USGS SRTM and GMTED2010 datasets, and NOAA’s ETOPO1. Each provider’s terms apply to its source data. The survey script fetches and samples the tiles. [Mapzen Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) · [Elevation source attributions and terms](https://github.com/tilezen/joerd/blob/master/docs/attribution.md) · [Survey builder](../../scripts/build_survey.py)

## Scanned materials and sky

| Asset and creator | Use in the scene | Source |
| --- | --- | --- |
| *Rusty Metal*, Rob Tuytel | Diffuse, roughness and displacement scans for the splice-plate close-up. The shader blends flat areas of the scan so the seams follow the modelled ironwork. | [Poly Haven](https://polyhaven.com/a/rusty_metal) · [Distributed maps](../../assets/textures/metal/) |
| *Rock Face 03*, photographed by Dario Barresi, processed by Rico Cilliers | Colour scan for the tidal rocks on Inchgarvie. The shader varies wetness with elevation. | [Poly Haven](https://polyhaven.com/a/rock_face_03) · [Distributed rock texture](../../assets/textures/rock/) |
| *Kloppenheim 06 (Pure Sky)*, Greg Zaal and Jarod Guest | The 2K HDR sky supplies the clouds and their reflections on water and metal. | [Poly Haven](https://polyhaven.com/a/kloppenheim_06_puresky) · [Distributed HDRI](../../assets/lighting/) |

Poly Haven releases all three assets under CC0. [Poly Haven licence](https://polyhaven.com/license) · [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)

## Crew and sound

**MakeHuman Community HM08.** The driver’s and fireman’s heads are adapted from the HM08 base mesh. The original OBJ credits Data Collection AB, Joel Palmius and Jonas Hauquier and includes a CC0 dedication. The scene adds caps, hair, work clothes and individual poses for the two men. [Original mesh and dedication](https://github.com/makehumancommunity/makehuman/blob/master/makehuman/data/3dobjs/base.obj) · [Distributed head geometry](../../assets/crew/crew_head.json.gz)

**Joseph Sardin / BigSoundBank.** Sardin recorded *Steam Locomotive #2* (sound 3018) in the first carriage of a moving steam train in Martel, France. The included 34-second excerpt runs from 00:31 to 01:05 in his recording. It provides the running sound beneath the synthesized exhaust beats, whistle, cylinder drains, cab sounds and estuary ambience. BigSoundBank releases the recording under CC0. [Recording and terms](https://bigsoundbank.com/steam-locomotive-2-s3018.html) · [Distributed excerpt](../../assets/audio/martel-first-car-3018.wav) · [Finished mix](../../film/soundtrack.wav)
