# GeoJSON and KML exports

The map's GeoJSON (`/api/airspaces`) and the KML export (`/api/export_kml`) are written by `openair-rs-py`, not by this app: `openair.geojson.convert_airspace_to_geojson` and `openair.kml.convert_airspace_to_kml`, on the typed airspaces of `openair.model.convert_raw_airspace`. The app passes them the active dataset and serves the result. Up to 0.2 the app carried its own copies of these modules; they moved into the library in 0.3.0, which describes the move in [its note on the export](https://github.com/simonsteiner/openair-rs-py/blob/v0.3.1/docs/geojson-kml-export.md). The app requires 0.3.1, which also rounds GeoJSON coordinates.

## What changed when the exports moved

Measured on all 14 example files in `app/examples/` (2,548 airspaces) by comparing the output of the app's last own converters with 0.3.1's, airspace by airspace.

GeoJSON:

- **Rings run counterclockwise,** as RFC 7946 asks: 2,016 rings were reversed; the other 532 geometries keep their order.
- **Coordinates have at most 7 decimals** (about 1 cm), as in the KML; no position moves by more than 5e-8 degrees. The GeoJSON is 73% of its former size: 3.1 MB to 2.3 MB for all 14, and 455,335 to 328,997 bytes for `Switzerland.txt`.
- **Line obstacles are coloured `#ff0000`** instead of `#FF0000`, the same red in lower case like the rest of the palette: 19 line obstacles.
- **An airspace without `AN` has `"name": null`** instead of `""`, and is described as `Unnamed airspace`. The browser prints `Unnamed airspace` for it. None of the example files has one.
- **A shape across the antimeridian is cut** into a `MultiPolygon` (a `MultiLineString` for a line obstacle), one part per side, as RFC 7946 asks. The browser's click lookup (`featurePolygons()` in `app/static/js/airspace.js`) reads both types, so such an airspace is found on either side of 180 degrees. None of the example files crosses it.
- **`AC UNC` airspaces with an `AY` type are classed by that type,** such as `FIS` instead of `UNC` (see ADR 0001). None of the example files has one; the statistics of all 14 are unchanged.

KML:

1. **Airspaces above the ground are coloured.** The KML library the app used dropped the style of a `MultiGeometry`, so they were drawn white: 1,185 of 2,548 airspaces (125 of 334 in `Switzerland.txt`).
2. **One style per colour,** without element ids: `Switzerland.txt` has 8 styles instead of 209.
3. **An unnamed airspace has no `<name>`** and is described as `Unnamed airspace`.
4. **Coordinates have at most 7 decimals** (about 1 cm) instead of up to 16; positions match within that rounding.
5. **Altitudes are rounded to 0.1 m,** the same metres the GeoJSON's `lowerMeters` and `upperMeters` carry: `AH 8202ft AMSL` is 2500 m, not 2499.9696 m. This changes 995 of 2,548 airspaces by at most 49.6 mm.
6. **An airspace across the antimeridian is cut** into one solid per side. None of the example files crosses it.

The files are 37% of their former size: 26.5 MB to 9.7 MB for all 14.

## Diagnostics

An airspace the exports cannot draw is skipped, not fatal, and logged as a warning on the `openair.geojson` or `openair.kml` logger. `app/utils/logging_utils.py` routes the `openair` logger through the app's handler, so these lines read `[WARNING] [openair.geojson] Skipping airspace ...`.
