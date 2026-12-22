"""Checks for a folder of GPX files. Set GPX_DIR to choose the folder. Each check yields the problems it finds."""
import os
import xml.etree.ElementTree as ET
from functools import cache
from pathlib import Path

NS = "{http://www.topografix.com/GPX/1/1}"
# Mainland South America plus Rapa Nui (109.5 W), which a first version of this check forgot.
LAT, LON = (-56.6, 13.5), (-109.6, -34.0)


@cache
def tracks():
    root = Path(os.environ["GPX_DIR"])
    found = {
        path.relative_to(root).as_posix(): [
            (float(p.get("lat")), float(p.get("lon")), p.findtext(f"{NS}ele")) for p in ET.parse(path).iter(f"{NS}trkpt")
        ]
        for path in sorted(root.rglob("*.gpx"))
    }
    if not found:
        raise FileNotFoundError(f"no GPX files in {root}")
    return found


def elevation_is_recorded():
    for name, points in tracks().items():
        values = [float(ele) for *_, ele in points if ele]
        if values and not any(values):
            yield f"{name}: 0 m at all {len(values)} points"


def tracks_are_distinct():
    seen = {}
    for name, points in tracks().items():
        key = tuple((round(lat, 5), round(lon, 5)) for lat, lon, _ in points)
        first = seen.setdefault(key, name)
        if first != name:
            yield f"{name}: same horizontal track as {first}"


def points_are_in_south_america():
    for name, points in tracks().items():
        if any(not (LAT[0] < lat < LAT[1] and LON[0] < lon < LON[1]) for lat, lon, _ in points):
            yield name
