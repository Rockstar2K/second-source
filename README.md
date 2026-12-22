# Second Source (prototype)

A small pytest plugin for checking data pipelines, including those written with AI. Each check is a card that says what is expected, where that expectation comes from and who confirmed it.

```toml
claim = "A mountain route is not at exactly 0 m at every point. In tracks converted from KML, that pattern means a placeholder altitude was read as a measurement. Non-zero altitudes in the same mode may be real: do not discard them."
source = "KML reference, LineString > altitudeMode: the default, clampToGround, ignores the altitude in <coordinates>. https://developers.google.com/kml/documentation/kmlreference#linestring"
confirmed_by = ""
check = "gpx_checks:elevation_is_recorded"
```

A card without a source fails. A card nobody has confirmed still runs, and the report lists it as unconfirmed.

## Run it

Needs Python 3.11 or later and pytest. The three example cards check a folder of GPX files:

```bash
git clone https://github.com/Rockstar2K/open-andes-gpx
git -C open-andes-gpx checkout 6440a51
GPX_DIR=open-andes-gpx/routes PYTHONPATH=. pytest -p second_source cards
```

On that catalogue (3,097 files at commit `6440a51`) two cards fail. 1,325 files have an elevation of 0 m at every point, and 540 have the same horizontal track as an earlier file. The third card passes. Its first version wrongly flagged three routes on Rapa Nui.

All 1,325 tracks are also at zero in the original KML file (downloaded 22 December 2026): 1,313 in the default altitude mode, which ignores the value, and 12 in `relativeToGround`, where zero means ground level. Another 1,769 tracks in the default mode have non-zero elevations, so discarding every altitude in that mode would lose data.

Tests for the plugin: `PYTHONPATH=. pytest tests`

## Status

Early prototype, written with an AI assistant. All three cards are still unconfirmed. `skills/second-source/SKILL.md` is a first draft of the agent skill and has not been tested with users. There is no comparison with AI-written tests yet. MIT licence.
