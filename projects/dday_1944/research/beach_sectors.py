#!/usr/bin/env python3
"""Beach sector strips for the D-Day highlights (beat key "highlight", area polygons), written to
research/osm/beach_sectors.json.

Sector limits are the ones Wikipedia gives (FACTS §6b):
  Omaha  8 km, from east of Vierville-sur-Mer to west of Sainte-Honorine-des-Pertes   [W3 lead]
  Gold   the landings, on the flat beach between Le Hamel and La Rivière (Jig, King)  [W4 lead]
  Juno   the shoreline between La Rivière and Saint-Aubin                              [W5 §Planning]
  Sword  8 km, from Ouistreham to Saint-Aubin-sur-Mer                                   [W6 lead]
Utah has no stated extent in the sources, so it gets no strip.

The shoreline itself is traced from the film's own Copernicus Sentinel-2 image (gis/satellite_s0/s1.jpg, 10 m):
the shore is the northernmost bright sand in each column (median over ~410 m, so harbour mouths and reefs do
not pull it about): the top of the beach at the time of the image (June 2025, modern coast). Each sector is the waterline between its two end points, widened to a strip
350 m to each side, so it covers the beach and the dunes behind it. Approximate; disclosed in meta.loss_note.

Run from the studio folder:  .venv\\Scripts\\python.exe projects/dday_1944/research/beach_sectors.py
"""
import json
import math
import os

import numpy as np
from PIL import Image, ImageFilter
from scipy import ndimage
from shapely.geometry import LineString

HERE = os.path.dirname(os.path.abspath(__file__))
PROJ = os.path.dirname(HERE)
Image.MAX_IMAGE_PIXELS = None

ENDS = {   # [lon, lat] of the sector limits (Wikipedia coordinates of the places named in the limits)
    "Omaha": ([-0.9039, 49.3750], [-0.8133, 49.3481]),      # Vierville-sur-Mer, Sainte-Honorine-des-Pertes
    "Gold": ([-0.5828, 49.3383], [-0.5283, 49.3319]),       # Le Hamel, La Rivière
    "Juno": ([-0.5283, 49.3319], [-0.3911, 49.3289]),       # La Rivière, Saint-Aubin-sur-Mer
    "Sword": ([-0.3911, 49.3289], [-0.2600, 49.2800]),      # Saint-Aubin-sur-Mer, Ouistreham
}
HALF_WIDTH_M = 350


def tile(lon):
    k = "s0" if lon < -0.8 else "s1"
    meta = json.load(open(os.path.join(PROJ, "gis", f"satellite_{k}.json")))
    return os.path.join(PROJ, "gis", f"satellite_{k}.jpg"), meta["extent"]


def waterline(a, b):
    """The longest sea/land edge in a window around the two end points, as a lon/lat LineString."""
    path, (e0, e1, e2, e3) = tile((a[0] + b[0]) / 2)
    img = Image.open(path).convert("RGB")
    w, h = img.size
    lon0, lon1 = min(a[0], b[0]) - 0.03, max(a[0], b[0]) + 0.03
    lat0, lat1 = min(a[1], b[1]) - 0.035, max(a[1], b[1]) + 0.05
    c0, c1 = int((lon0 - e0) / (e2 - e0) * w), int((lon1 - e0) / (e2 - e0) * w)
    r0, r1 = int((e3 - lat1) / (e3 - e1) * h), int((e3 - lat0) / (e3 - e1) * h)
    sub = np.asarray(img.crop((c0, r0, c1, r1))).astype(int)
    R, B, M = sub[..., 0], sub[..., 2], sub.mean(axis=2)
    # the beach is a continuous band of bright sand: per column, the northernmost sand pixel is the shore (offshore
    # reefs and weed are dark, towns grey, fields lie south of the beach); columns without sand (harbour mouths)
    # are filled in from their neighbours, and a running median over ~410 m smooths the line
    sand = (M > 140) & (R > B + 30)
    sand = np.asarray(Image.fromarray((sand * 255).astype(np.uint8)).filter(ImageFilter.MedianFilter(3))) > 127
    has = sand.any(axis=0)
    land_row = np.where(has, np.argmax(sand, axis=0), np.nan).astype(float)
    idx = np.arange(len(land_row))
    land_row = np.interp(idx, idx[has], land_row[has])
    land_row = ndimage.median_filter(land_row, size=41, mode="nearest")
    sea = sand
    cols = np.arange(sea.shape[1])
    lon = lon0 + (cols + 0.5) / (c1 - c0) * (lon1 - lon0)
    lat = lat1 - (land_row + 0.5) / (r1 - r0) * (lat1 - lat0)
    return LineString(np.c_[lon, lat])


def metric(lat_ref):
    kx, ky = 111320 * math.cos(math.radians(lat_ref)), 110570
    return (lambda p: (p[0] * kx, p[1] * ky)), (lambda p: (p[0] / kx, p[1] / ky))


def strip(name):
    a, b = ENDS[name]
    line = waterline(a, b)
    fwd, back = metric((a[1] + b[1]) / 2)
    m = LineString([fwd(p) for p in line.coords])
    xa, xb = sorted((fwd(a)[0], fwd(b)[0]))      # the sector runs between the end points' longitudes
    piece = LineString([p for p in m.coords if xa <= p[0] <= xb]).simplify(20)
    poly = piece.buffer(HALF_WIDTH_M, cap_style="flat", join_style="round").simplify(15)
    coords = [[round(x, 5), round(y, 5)] for x, y in (back(p) for p in poly.exterior.coords)]
    return coords, round(piece.length / 1000, 1)


def main():
    out = {}
    for name in ENDS:
        coords, km = strip(name)
        out[name] = coords
        print(f"[Beaches] {name}: waterline {km} km, {len(coords)} points")
    with open(os.path.join(HERE, "osm", "beach_sectors.json"), "w", encoding="utf-8") as f:
        json.dump(out, f)


if __name__ == "__main__":
    main()
