#!/usr/bin/env python3
"""Areas and lines for the Six-Day War highlights and traces (FACTS §7), written to research/osm/areas.json.

From Natural Earth 10m v5.1.1 (public domain), modern definitions, disclosed in meta.loss_note:
  gaza        NE "Gaza" (its outline is the 1949 line: the pre-war Egyptian-held strip)
  west_bank   NE "West Bank" + "East Jerusalem" + the two no-man's-land polygons (Latrun, Jerusalem): the ground east of
              the 1949 line; NE's separate "Mount Scopus" polygon is left out (an Israeli enclave in 1967)
  east_jerusalem  NE "East Jerusalem"
  golan       NE "Golan Heights" + "UNDOF Zone": approximates the 1967 conquest (NE has no 1967 Purple Line; its Golan
              polygon is the post-1974 line, Quneitra lies in the UNDOF zone)
  sinai       NE Egypt east of a line down the Suez Canal and the Gulf of Suez: "Sinai Peninsula, approximate"
  armistice_wb   the 1949 line between Israel and the West Bank: where the merged West Bank polygon meets NE Israel
  armistice_gaza the 1949 line around Gaza on the land side: where NE Gaza meets NE Israel and Egypt

Run from the studio folder:  .venv\\Scripts\\python.exe projects/six_day_war_1967/research/build_areas.py
"""
import io
import json
import os
import zipfile

import geopandas as gpd
import requests
from shapely.geometry import LineString, MultiLineString, Polygon, mapping
from shapely.ops import linemerge, unary_union

HERE = os.path.dirname(os.path.abspath(__file__))
CACHE = os.path.join(HERE, "ne_cache")
NE = "https://naciscdn.org/naturalearth/10m/cultural/{}.zip"
HEADERS = {"User-Agent": "EraOverlayStudio/1.0 (historical map films)"}

# Western limit of the Sinai: down the Suez Canal (Port Said, Qantara, Ismailia, the Bitter Lakes, Suez) and the
# middle of the Gulf of Suez (water, so the exact line there does not matter). Places from FACTS §6 [WC].
SINAI_WEST = [[32.31, 31.45], [32.31, 31.26], [32.312, 30.86], [32.30, 30.60], [32.37, 30.38], [32.45, 30.20],
              [32.56, 29.95], [32.75, 29.45], [33.20, 28.75], [33.80, 27.95], [34.20, 27.60]]


def layer(name):
    d = os.path.join(CACHE, name)
    if not os.path.isdir(d):
        os.makedirs(d, exist_ok=True)
        r = requests.get(NE.format(name), headers=HEADERS, timeout=300)
        r.raise_for_status()
        zipfile.ZipFile(io.BytesIO(r.content)).extractall(d)
    return gpd.read_file(d)


def ring(poly):
    """Exterior of the largest part, as [[lon, lat], ...] rounded to 4 decimals."""
    if poly.geom_type == "MultiPolygon":
        poly = max(poly.geoms, key=lambda g: g.area)
    return [[round(x, 4), round(y, 4)] for x, y in poly.exterior.coords]


def lines(geom, min_len=0.02):
    """Shared edges as a list of lines ([[lon, lat], ...]), short slivers dropped."""
    if geom.is_empty:
        return []
    parts = linemerge(geom) if geom.geom_type in ("MultiLineString", "GeometryCollection") else geom
    parts = list(parts.geoms) if hasattr(parts, "geoms") else [parts]
    return [[[round(x, 4), round(y, 4)] for x, y in p.coords] for p in parts
            if isinstance(p, LineString) and p.length >= min_len]


def main():
    disp = layer("ne_10m_admin_0_disputed_areas")
    countries = layer("ne_10m_admin_0_countries")
    by = lambda n: disp[disp["BRK_NAME"] == n].geometry.union_all()
    country = lambda n: countries[countries["ADMIN"] == n].geometry.union_all()

    gaza = by("Gaza")
    wb = unary_union([by("West Bank"), by("East Jerusalem"), by("No Man's Land (Fort Latrun)"),
                      by("No Man's Land (Jerusalem)")]).buffer(0.0005).buffer(-0.0005)
    golan = unary_union([by("Golan Heights"), by("UNDOF Zone")]).buffer(0.0005).buffer(-0.0005)
    israel = country("Israel")
    egypt = country("Egypt")
    east = Polygon(SINAI_WEST + [[36.0, 27.6], [36.0, 31.45]])
    sinai = egypt.intersection(east)

    # the armistice lines: edges each area shares with Israel (and, for Gaza, with Egypt), traced along the area
    tol = 0.003
    wb_line = wb.boundary.intersection(israel.buffer(tol))
    gaza_line = gaza.boundary.intersection(unary_union([israel, egypt]).buffer(tol))

    out = {
        "gaza": ring(gaza), "west_bank": ring(wb), "east_jerusalem": ring(by("East Jerusalem")),
        "golan": ring(golan), "sinai": ring(sinai),
        "armistice_wb": lines(wb_line), "armistice_gaza": lines(gaza_line),
    }
    os.makedirs(os.path.join(HERE, "osm"), exist_ok=True)
    with open(os.path.join(HERE, "osm", "areas.json"), "w", encoding="utf-8") as f:
        json.dump(out, f)
    for k, v in out.items():
        n = len(v) if k.startswith("armistice") else len(v)
        pts = sum(len(x) for x in v) if k.startswith("armistice") else len(v)
        print(f"[Areas] {k}: {n} {'lines' if k.startswith('armistice') else 'points'} ({pts} points)")


if __name__ == "__main__":
    main()
