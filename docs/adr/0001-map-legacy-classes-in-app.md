# Map legacy class tokens after parsing, not with `normalize_legacy_classes`

`openair-rs-py` 0.2 returns the raw `AC` token as an airspace's class, while colors, the legend and labels are keyed on the class names 0.1.x returned (`"R"` was `"Restricted"`). We map tokens to display classes after parsing and leave `openair`'s `normalize_legacy_classes` off, because that option raises when a legacy `AC` token disagrees with an existing `AY` type, failing the whole file, and real French files do that thousands of times.

The mapping first lived in this app as `display_class()` in `app/model/openair_types.py`. Since `openair-rs-py` 0.3.0 it lives in the library, as `openair.model.display_class(ac, ay)` behind `Airspace.airspace_class`, and the app keeps no copy. The decision to leave `normalize_legacy_classes` off is unchanged.

## Consequences

- OpenAir v2 airspaces written as `AC UNC` get their display class from the `AY` type, using the same names the legacy tokens map to, so both spellings of one airspace look alike.
- Since 0.3.0 that holds for every `AY` type, not only the eight that normalization writes: `AC UNC` with `AY FIS` is listed as `FIS`, where the app's own mapping showed `UNC`. In the library's France example this moves 137 of 1,646 airspaces.
- A class token nobody maps is shown as-is in the default color instead of failing the file.
