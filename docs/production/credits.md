# Sources and asset credits

[Film](../../README.md) · [Production workflow](workflow.md)

## Historical records

**The Forth Bridge.** W. Westhofen’s 1890 engineering account supplies the principal dimensions, shapes of the cantilever members, order of erection, hydraulic riveting practice, rail section, granite piers and bearing details. The model converts the recorded dimensions to metres. Intermediate panel elevations, the camera moves and the compressed construction timing were chosen for the film. [General description](https://en.wikisource.org/wiki/The_Forth_Bridge/General_Description_of_the_Structure) · [Cantilever members](https://en.wikisource.org/wiki/The_Forth_Bridge/The_Members_forming_the_Cantilevers) · [Construction sequence](https://en.wikisource.org/wiki/The_Forth_Bridge/Building_out_of_the_Cantilevers) · [Rivetting](https://en.wikisource.org/wiki/The_Forth_Bridge/Rivetting) · [Permanent way](https://en.wikisource.org/wiki/The_Forth_Bridge/The_Permanent_Way) · [Bedplates](https://en.wikisource.org/wiki/The_Forth_Bridge/Bedplates) · [Circular granite piers](https://en.wikisource.org/wiki/The_Forth_Bridge/The_Circular_Granite_Piers)

**Locomotive photograph.** Historic Environment Scotland, archive image DP 108475, shows a North British Railway locomotive circa 1890. The photograph guided the outline of the cab roof, driving-wheel covers, smokebox and fittings. The train’s identity, livery, consist and performance in this film are interpreted. The archive photograph is linked at its source. The locomotive images distributed here are renders of the model. [Photograph and collection caption](https://blog.historicenvironment.scot/2017/05/six-fun-facts-forth-bridge/)

## Drawings used in the model

The bridge structure uses W. Westhofen’s *The Forth Bridge* (1890). The engineering account provides the 680-foot cantilever arms and 350-foot suspended spans. The structure generator cites Plate III and the chapter on the cantilever members; it interpolates intermediate panel positions. [Plate III, left half: general elevation and plan](https://en.wikisource.org/wiki/Page:Forth_Bridge_%281890%29.djvu/86) · [Plate III, right half](https://en.wikisource.org/wiki/Page:Forth_Bridge_%281890%29.djvu/87) · [Book and list of plates](https://en.wikisource.org/wiki/The_Forth_Bridge) · [Bridge generator](../../src/forth/structure.py)

**Tower foot and bearing.** On page 42, figures 89–94 show the side, section and plan views of the steelwork where several large members meet at a tower foot. Those views guided the shape of the junction. The accompanying *Bedplates* text describes the stack of plates and the 48 holes for holding-down bolts. In the film, the ribs, plates and bolts sit above the granite in the bearing close-up at frame 645. [1890 drawing, page 42](https://commons.wikimedia.org/wiki/File:Forth_Bridge_%281890%29_Figs._89_to_93,_Page_42.png) · [Bedplates chapter](https://en.wikisource.org/wiki/The_Forth_Bridge/Bedplates) · [Rendered frame](../images/pier-bearing.jpg)

![Westhofen, page 42. Sections, plan and side view of the steel members meeting at the tower foot, figures 89–94 as printed.](../images/westhofen-bedplates.png)

**Rail and fastenings.** On page 61, figure 155 shows the lengthwise teak sleeper inside its trough with a fishplate under the rail joint. Figure 156 shows the hollow cross-section of the rail itself. The near-track model uses this profile and the joint beneath the rail, where the camera follows the driving wheels. [1890 drawing, page 61](https://commons.wikimedia.org/wiki/File:Forth_Bridge_%281890%29_Figs._155_and_156,_Page_61.png) · [Permanent way chapter](https://en.wikisource.org/wiki/The_Forth_Bridge/The_Permanent_Way) · [Rail and bearing geometry](../../src/forth/ironwork.py)

![Westhofen, page 61. Figure 155 shows the track assembly across the trough; figure 156 enlarges the rail section.](../images/westhofen-rail-section.png)

Both engineering illustrations are public-domain scans credited to Westhofen on Wikimedia Commons. For the locomotive we used the three-quarter photograph DP 108475 linked above. The curved cab opening, driving-wheel covers and smokebox outline were matched to that view; the monochrome print leaves the paint colours open to interpretation.

## Landscape data

**© OpenStreetMap contributors.** Water polygons and land cover were obtained from OpenStreetMap through OpenFreeMap and OpenMapTiles, with the island outline from OSM way 319902276. The OSM-derived shoreline and land-cover data in the distributed terrain survey are available under the Open Database License 1.0. The film carries a shoreline attribution in its end shot. [OSM attribution and licence](https://www.openstreetmap.org/copyright) · [ODbL 1.0](https://opendatacommons.org/licenses/odbl/1-0/) · [Inchgarvie outline](https://www.openstreetmap.org/way/319902276) · [OpenFreeMap](https://openfreemap.org/) · [OpenMapTiles](https://openmaptiles.org/) · [Survey data](../../assets/terrain/estuary-survey.npz)

**Mapzen Terrain Tiles.** The survey blends modern Terrarium elevation tiles at zoom levels 11 and 13. The original tile source metadata identifies European Union Copernicus EU-DEM, USGS SRTM and GMTED2010, and NOAA ETOPO1 among the elevation sources for this area. The providers retain their respective source terms. The terrain script records how to fetch and sample the tiles. [Mapzen Terrain Tiles](https://registry.opendata.aws/terrain-tiles/) · [Elevation source attributions and terms](https://github.com/tilezen/joerd/blob/master/docs/attribution.md) · [Survey builder](../../scripts/build_survey.py)

## Scanned materials and sky

| Asset and creator | Use in the scene | Source |
| --- | --- | --- |
| *Rusty Metal*, Rob Tuytel | Diffuse, roughness and displacement scans for the close-up splice plates. Flat regions were blended to avoid importing structural seams from the scan. | [Poly Haven](https://polyhaven.com/a/rusty_metal) · [Distributed maps](../../assets/textures/metal/) |
| *Rock Face 03*, photographed by Dario Barresi, processed by Rico Cilliers | Colour scan for the tidal rocks on Inchgarvie. The shader varies wetness with elevation. | [Poly Haven](https://polyhaven.com/a/rock_face_03) · [Distributed rock texture](../../assets/textures/rock/) |
| *Kloppenheim 06 (Pure Sky)*, Greg Zaal and Jarod Guest | The 2K HDR sky provides the cloud field and environmental reflections across the water and metal. | [Poly Haven](https://polyhaven.com/a/kloppenheim_06_puresky) · [Distributed HDRI](../../assets/lighting/) |

These three assets are provided by Poly Haven under CC0. [Poly Haven licence](https://polyhaven.com/license) · [CC0 1.0](https://creativecommons.org/publicdomain/zero/1.0/)

## Crew and sound

**MakeHuman Community HM08.** The crew heads use an extracted and modified portion of the HM08 base mesh. The upstream OBJ credits Data Collection AB, Joel Palmius and Jonas Hauquier and carries a CC0 dedication. Caps, hair, work clothes and poses were made for the footplate scene. [Original mesh and dedication](https://github.com/makehumancommunity/makehuman/blob/master/makehuman/data/3dobjs/base.obj) · [Distributed head geometry](../../assets/crew/crew_head.json.gz)

**Joseph SARDIN / BigSoundBank.** *Steam Locomotive #2*, sound 3018, was recorded from the first carriage of a running steam locomotive in Martel, France. The distributed 34-second excerpt covers 00:31–01:05 of that recording. The production mix uses the excerpt for the running train and adds wheel-timed exhaust, whistle, cylinder drains, cab sounds and estuary ambience. BigSoundBank makes the recording available under CC0. [Recording and terms](https://bigsoundbank.com/steam-locomotive-2-s3018.html) · [Distributed excerpt](../../assets/audio/martel-first-car-3018.wav) · [Finished mix](../../film/soundtrack.wav)
