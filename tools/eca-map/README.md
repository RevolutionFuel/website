# Sulphur emission control area map

`assets/img/guide/sulphur-emission-control-areas.svg` (20 Dec 2026), shown in the Yacht Fuel Guide (summary page and
section 3.3). Boundaries are simplified: national 200 nm zones are approximated from Natural Earth 1:50m outlines
(public domain, via the `world-atlas` npm package), with the MARPOL boundary lines for the Mediterranean, Baltic and
North Sea. Colours are the brand tokens; Inter is embedded as a subset.

To remake it (after a new ECA, or a change of status): in a working folder, convert `countries-50m.json` and
`land-50m.json` from `world-atlas@2.0.2` to GeoJSON with `topojson-client`, then run `python3 zones.py` and
`python3 draw.py` (needs numpy, scipy, shapely, rasterio, fonttools) and copy the SVG into `assets/img/guide/`.
Update the legend dates, the footnote ("December 2026") and the guide captions to match.
