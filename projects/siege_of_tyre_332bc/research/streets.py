"""Today's streets of Tyre from OpenStreetMap (© OpenStreetMap contributors, ODbL), for segment 7 ("Land becomes
streets"). Reads an Overpass `out geom` download (highway = trunk, primary, secondary, tertiary, residential,
unclassified in 33.262-33.285 N, 35.195-35.225 E, fetched 14 Dec 2026) and writes gis/streets.json:
{"lines": [[[lon, lat], ...], ...], "major": [bool, ...], "credit": ...}.

    python3 -I projects/siege_of_tyre_332bc/research/streets.py <overpass.json>
"""
import json
import os
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
src = json.load(open(sys.argv[1], encoding="utf-8"))
lines, major = [], []
for el in src.get("elements", []):
    g = el.get("geometry") or []
    if el.get("type") != "way" or len(g) < 2:
        continue
    lines.append([[round(p["lon"], 5), round(p["lat"], 5)] for p in g])
    major.append(el.get("tags", {}).get("highway") in ("trunk", "primary", "secondary", "tertiary"))
out = {"lines": lines, "major": major, "credit": "© OpenStreetMap contributors (ODbL)",
       "fetched": "2026-12-14", "bbox": [35.195, 33.262, 35.225, 33.285]}
json.dump(out, open(os.path.join(os.path.dirname(HERE), "gis", "streets.json"), "w"))
print(len(lines), "streets,", sum(major), "major")
