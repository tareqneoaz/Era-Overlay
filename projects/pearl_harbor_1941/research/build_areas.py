#!/usr/bin/env python3
"""Writes research/osm/areas.json: the outline of Oahu for the island highlight, taken from the film's own Natural
Earth 1:10m land layer (gis/natural_earth.geojson, public domain), in the film's 0-360 longitudes.

Run after the map data fetch:  .venv\\Scripts\\python.exe projects/pearl_harbor_1941/research/build_areas.py
then rerun build_story.py.
"""
import json
import os

import geopandas as gpd
from shapely.geometry import Point

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)


def main():
    gdf = gpd.read_file(os.path.join(PROJ, "gis", "natural_earth.geojson"))
    land = gdf[gdf.get("layer", "land") == "land"] if "layer" in gdf.columns else gdf
    probe = Point(202.0, 21.45)                      # central Oahu (lon + 360)
    best = None
    for geom in land.geometry:
        for poly in getattr(geom, "geoms", [geom]):
            if poly.geom_type == "Polygon" and poly.contains(probe):
                best = poly
    if best is None:
        raise SystemExit("Oahu not found in gis/natural_earth.geojson")
    ring = best.simplify(0.004).exterior.coords
    out = {"oahu": [[round(x, 4), round(y, 4)] for x, y in ring]}
    os.makedirs(os.path.join(HERE, "osm"), exist_ok=True)
    with open(os.path.join(HERE, "osm", "areas.json"), "w", encoding="utf-8") as f:
        json.dump(out, f)
    print(f"[Areas] Oahu outline: {len(out['oahu'])} points")


if __name__ == "__main__":
    main()
