#!/usr/bin/env python3
"""
Fetches and caches the real base-map data for a project into projects/<slug>/gis/:
  natural_earth.geojson   land, lakes, rivers (Natural Earth 1:10m) for the film's whole extent
  minimap.geojson         countries + lakes (Natural Earth 1:50m) for the regional minimap
  local_features.geojson  rivers, streams, lakes and woods (OpenStreetMap via Overpass) for close-up maps
  elevation.npz           terrain heights (Mapzen Terrain Tiles) for hillshade and contour lines
  satellite.jpg/.json     aerial imagery (USGS National Map NAIP, public domain) when story meta
                          "map_style" is "satellite" (United States)
  satellite_*.jpg/.json   outside the US ("satellite_source": "nasa"): NASA GIBS Blue Marble + Landsat WELD
                          tiles (public domain), plus satellite_s{k}.jpg 10 m Copernicus Sentinel-2 close-up
                          tiles reprojected from locally downloaded scenes (meta "sentinel")
Natural Earth downloads are shared across projects in data/naturalearth/.
A failed download writes nothing, so the next run simply tries again; the renderer draws
whatever real layers exist and never substitutes invented terrain.
"""
import os
import io
import sys
import json
import math
import argparse
import requests
import numpy as np

sys.path.insert(0, os.path.abspath(os.path.join(os.path.dirname(__file__), "..")))
from engine.geo import project_extent, minimap_bbox, pad_bbox

OVERPASS_URLS = [
    "https://overpass-api.de/api/interpreter",
    "https://overpass.private.coffee/api/interpreter",
    "https://overpass.kumi.systems/api/interpreter",
]
NE_BASE = "https://naciscdn.org/naturalearth"
NE_CACHE = os.path.join("data", "naturalearth")
TERRAIN_URL = "https://s3.amazonaws.com/elevation-tiles-prod/terrarium/{z}/{x}/{y}.png"
HEADERS = {"User-Agent": "EraOverlayStudio/1.0 (historical map films)"}

# Extent thresholds (degrees of the larger side) deciding which OpenStreetMap detail is worth fetching
LOCAL_DETAIL_MAX_SPAN = 0.6   # streams, ponds and woods
RIVERS_ONLY_MAX_SPAN = 4.0    # named rivers and canals only; above this Natural Earth is enough


def _ne_layer(scale, theme, name):
    """Downloads a Natural Earth layer once into data/naturalearth/ and returns the local zip path."""
    os.makedirs(NE_CACHE, exist_ok=True)
    path = os.path.join(NE_CACHE, f"ne_{scale}_{name}.zip")
    if not os.path.exists(path):
        url = f"{NE_BASE}/{scale}/{theme}/ne_{scale}_{name}.zip"
        print(f"[GIS] Downloading Natural Earth {scale} {name}...")
        resp = requests.get(url, headers=HEADERS, timeout=180)
        resp.raise_for_status()
        with open(path + ".part", "wb") as f:
            f.write(resp.content)
        os.replace(path + ".part", path)
    return path


def _clip_layers(layers, bbox, out_path):
    """Clips Natural Earth layers to bbox and writes them as one GeoJSON with a `layer` property."""
    import geopandas as gpd
    import pandas as pd
    frames = []
    for layer_name, zip_path, keep_cols in layers:
        gdf = gpd.read_file(zip_path)
        gdf = gdf[gdf.geometry.notna()]
        if bbox[2] > 180.0:
            # Pacific films (meta "lon360", Pearl Harbor, Dec 2026) use longitudes 0..360 so a view can cross the
            # antimeridian: a copy of the world shifted 360 degrees east supplies everything past 180 (Natural Earth
            # already splits features at 180, so the two copies meet cleanly)
            east = gdf.copy()
            east["geometry"] = east.geometry.translate(xoff=360.0)
            gdf = gpd.GeoDataFrame(pd.concat([gdf, east], ignore_index=True), crs=gdf.crs)
        gdf = gdf.cx[bbox[0]:bbox[2], bbox[1]:bbox[3]]
        if gdf.empty:
            continue
        gdf = gdf.copy()
        gdf["geometry"] = gdf.geometry.clip_by_rect(*bbox)
        gdf = gdf[~gdf.geometry.is_empty]
        cols = {c.lower(): c for c in gdf.columns}
        out = gpd.GeoDataFrame({"layer": layer_name}, index=gdf.index, geometry=gdf.geometry, crs=gdf.crs)
        for col in keep_cols:
            out[col] = gdf[cols[col]] if col in cols else None
        frames.append(out)
    if not frames:
        return
    merged = gpd.GeoDataFrame(pd.concat(frames, ignore_index=True), crs=frames[0].crs)
    merged.to_file(out_path, driver="GeoJSON")


def fetch_natural_earth(story, gis_dir):
    out_main = os.path.join(gis_dir, "natural_earth.geojson")
    if not os.path.exists(out_main):
        extent = pad_bbox(project_extent(story), 0.25)
        _clip_layers([
            ("land", _ne_layer("10m", "physical", "land"), []),
            ("lake", _ne_layer("10m", "physical", "lakes"), ["name"]),
            ("river", _ne_layer("10m", "physical", "rivers_lake_centerlines"), ["name", "scalerank"]),
            ("river", _ne_layer("10m", "physical", "rivers_europe"), ["name", "scalerank"]),
        ], extent, out_main)
        print(f"[GIS] Wrote {out_main}")

    out_mini = os.path.join(gis_dir, "minimap.geojson")
    if not os.path.exists(out_mini):
        mini = pad_bbox(minimap_bbox(story), 0.05)
        _clip_layers([
            ("country", _ne_layer("50m", "cultural", "admin_0_countries"), ["name", "label_x", "label_y", "labelrank", "mapcolor7"]),
            ("lake", _ne_layer("50m", "physical", "lakes"), ["name"]),
            ("river", _ne_layer("50m", "physical", "rivers_lake_centerlines"), ["name", "scalerank"]),
            ("city", _ne_layer("50m", "cultural", "populated_places_simple"), ["name", "scalerank", "featurecla"]),
        ], mini, out_mini)
        print(f"[GIS] Wrote {out_mini}")


def _overpass(query):
    last_err = None
    for url in OVERPASS_URLS:
        try:
            resp = requests.post(url, data={"data": query}, headers=HEADERS, timeout=150)
            if resp.status_code == 200:
                return resp.json()
            last_err = f"HTTP {resp.status_code} from {url}"
        except Exception as e:
            last_err = f"{url}: {e}"
        print(f"[GIS] Overpass attempt failed ({last_err}); trying next server...")
    raise RuntimeError(last_err)


def _osm_to_features(elements):
    """Converts Overpass `out geom` ways and multipolygon relations into GeoJSON features."""
    from shapely.geometry import LineString, Polygon, mapping
    from shapely.ops import linemerge, polygonize, unary_union

    def layer_of(tags):
        if "waterway" in tags:
            return "river"
        if tags.get("natural") == "water":
            return "water"
        if tags.get("natural") == "wood" or tags.get("landuse") == "forest":
            return "wood"
        return None

    features = []
    for el in elements:
        tags = el.get("tags", {})
        layer = layer_of(tags)
        if layer is None:
            continue
        props = {"layer": layer, "name": tags.get("name:en") or tags.get("name"), "kind": tags.get("waterway") or tags.get("water")}
        geom = None
        if el["type"] == "way" and len(el.get("geometry", [])) >= 2:
            pts = [(p["lon"], p["lat"]) for p in el["geometry"]]
            if layer == "river":
                geom = LineString(pts)
            elif len(pts) >= 4 and pts[0] == pts[-1]:
                geom = Polygon(pts)
        elif el["type"] == "relation":
            rings = {"outer": [], "inner": []}
            for m in el.get("members", []):
                if m.get("type") == "way" and len(m.get("geometry", [])) >= 2:
                    rings["outer" if m.get("role") != "inner" else "inner"].append(
                        LineString([(p["lon"], p["lat"]) for p in m["geometry"]]))
            if layer == "river":
                geom = linemerge(rings["outer"]) if rings["outer"] else None
            elif rings["outer"]:
                outer = unary_union(list(polygonize(linemerge(rings["outer"]))))
                if rings["inner"]:
                    outer = outer.difference(unary_union(list(polygonize(linemerge(rings["inner"])))))
                geom = outer
        if geom is not None and not geom.is_empty:
            if not geom.is_valid:
                geom = geom.buffer(0)
            features.append({"type": "Feature", "properties": props, "geometry": mapping(geom)})
    return features


def fetch_osm_local(story, gis_dir):
    out_path = os.path.join(gis_dir, "local_features.geojson")
    if os.path.exists(out_path):
        return
    min_lon, min_lat, max_lon, max_lat = project_extent(story)
    span = max(max_lon - min_lon, max_lat - min_lat)
    if span > RIVERS_ONLY_MAX_SPAN:
        print("[GIS] Map is continental scale; Natural Earth rivers are used instead of OpenStreetMap.")
        return
    area = f"({min_lat},{min_lon},{max_lat},{max_lon})"
    if span <= LOCAL_DETAIL_MAX_SPAN:
        parts = [f'way["waterway"~"^(river|stream|canal)$"]{area};',
                 f'nwr["natural"="water"]{area};',
                 f'nwr["natural"="wood"]{area};',
                 f'nwr["landuse"="forest"]{area};']
    else:
        parts = [f'way["waterway"~"^(river|canal)$"]{area};',
                 f'relation["natural"="water"]["name"]{area};']
    query = f"[out:json][timeout:120];({''.join(parts)});out geom;"
    print("[GIS] Downloading OpenStreetMap rivers, water and woods (can take about a minute)...")
    data = _overpass(query)
    fc = {"type": "FeatureCollection", "features": _osm_to_features(data.get("elements", []))}
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(fc, f)
    print(f"[GIS] Wrote {out_path} ({len(fc['features'])} features)")


def _lonlat_to_tile(lon, lat, z):
    n = 2 ** z
    x = (lon + 180.0) / 360.0 * n
    y = (1.0 - math.asinh(math.tan(math.radians(lat))) / math.pi) / 2.0 * n
    return x, y


def _tile_y_to_lat(y, z):
    return math.degrees(math.atan(math.sinh(math.pi * (1 - 2 * y / 2 ** z))))


def fetch_elevation(story, gis_dir):
    """Stitches Terrarium elevation tiles over the film's extent, resampled to an even lon/lat grid.
    meta "profile_elevation": {"bbox": [lon0, lat0, lon1, lat1]} also fetches a detailed grid of a small area into
    gis/elevation_profile.npz, which the ridge-profile panel uses when it covers the slice (Six-Day War, Dec 2026:
    a film spanning a whole region has a coarse main grid, too coarse for a 3 km escarpment)."""
    out_path = os.path.join(gis_dir, "elevation.npz")
    if not os.path.exists(out_path):
        _elevation_grid(project_extent(story), out_path)
    pe_cfg = story["meta"].get("profile_elevation")
    pe_path = os.path.join(gis_dir, "elevation_profile.npz")
    if pe_cfg and not os.path.exists(pe_path):
        _elevation_grid(pe_cfg["bbox"], pe_path)


def _elevation_grid(bbox, out_path):
    from PIL import Image
    min_lon, min_lat, max_lon, max_lat = bbox

    # Pick the most detailed zoom keeping the extent under about 3,600 px wide and 120 tiles
    z = 14
    while z > 2:
        x0, y0 = _lonlat_to_tile(min_lon, max_lat, z)
        x1, y1 = _lonlat_to_tile(max_lon, min_lat, z)
        tiles = (int(x1) - int(x0) + 1) * (int(y1) - int(y0) + 1)
        if (x1 - x0) * 256 <= 3600 and tiles <= 120:
            break
        z -= 1
    x0, y0 = _lonlat_to_tile(min_lon, max_lat, z)
    x1, y1 = _lonlat_to_tile(max_lon, min_lat, z)
    tx0, ty0, tx1, ty1 = int(x0), int(y0), int(x1), int(y1)

    print(f"[GIS] Downloading {(tx1 - tx0 + 1) * (ty1 - ty0 + 1)} terrain tiles (zoom {z})...")
    mosaic = np.zeros(((ty1 - ty0 + 1) * 256, (tx1 - tx0 + 1) * 256), dtype=np.float32)
    for ty in range(ty0, ty1 + 1):
        for tx in range(tx0, tx1 + 1):
            resp = requests.get(TERRAIN_URL.format(z=z, x=tx % (2 ** z), y=ty), headers=HEADERS, timeout=60)
            resp.raise_for_status()
            rgb = np.asarray(Image.open(io.BytesIO(resp.content)).convert("RGB"), dtype=np.float32)
            elev = rgb[..., 0] * 256.0 + rgb[..., 1] + rgb[..., 2] / 256.0 - 32768.0
            mosaic[(ty - ty0) * 256:(ty - ty0 + 1) * 256, (tx - tx0) * 256:(tx - tx0 + 1) * 256] = elev

    # Pixel centres: longitude is linear in x; latitude follows the Mercator curve in y
    n_rows, n_cols = mosaic.shape
    px_x = tx0 + (np.arange(n_cols) + 0.5) / 256.0
    px_y = ty0 + (np.arange(n_rows) + 0.5) / 256.0
    lons = px_x / 2 ** z * 360.0 - 180.0
    row_lats = np.array([_tile_y_to_lat(y, z) for y in px_y])

    # Crop to the extent and resample rows onto evenly spaced latitudes (north at index 0)
    col_mask = (lons >= min_lon) & (lons <= max_lon)
    lons = lons[col_mask]
    mosaic = mosaic[:, col_mask]
    keep = (row_lats >= min_lat) & (row_lats <= max_lat)
    lats = np.linspace(row_lats[keep].max(), row_lats[keep].min(), int(keep.sum()))
    flip = row_lats[::-1]
    even = np.empty((len(lats), len(lons)), dtype=np.float32)
    for c in range(len(lons)):
        even[:, c] = np.interp(lats, flip, mosaic[::-1, c])
    np.savez_compressed(out_path, elevation=np.maximum(even, 0.0), lons=lons, lats=lats)
    print(f"[GIS] Wrote {out_path} ({even.shape[1]}x{even.shape[0]} grid)")


NAIP_URL = "https://imagery.nationalmap.gov/arcgis/rest/services/USGSNAIPImagery/ImageServer/exportImage"
SAT_MAX_PX = 9000      # longest side of the stored mosaic (memory on this PC)
SAT_CHUNK = 1500       # small requests: the service times out on big ones (max 4000 px)


GIBS_WMS = "https://gibs.earthdata.nasa.gov/wms/epsg4326/best/wms.cgi"


def _gibs_image(layer, bbox, w, h, time=None, chunk=2048):
    """A NASA GIBS WMS image of bbox at w x h px, fetched in chunks (public-domain NASA/USGS imagery)."""
    from PIL import Image
    import time as _t
    out = Image.new("RGB", (w, h))
    for py0 in range(0, h, chunk):
        for px0 in range(0, w, chunk):
            px1, py1 = min(w, px0 + chunk), min(h, py0 + chunk)
            lon0 = bbox[0] + px0 / w * (bbox[2] - bbox[0])
            lon1 = bbox[0] + px1 / w * (bbox[2] - bbox[0])
            lat1 = bbox[3] - py0 / h * (bbox[3] - bbox[1])
            lat0 = bbox[3] - py1 / h * (bbox[3] - bbox[1])
            # longitudes past 180 (meta "lon360") are requested as their -180..180 twins; a chunk that straddles
            # the antimeridian is fetched as two pieces split at the pixel column where it crosses 180
            cuts = [(px0, px1, lon0, lon1)]
            if lon0 < 180.0 < lon1:
                pc = px0 + max(1, min(px1 - px0 - 1, int(round((180.0 - bbox[0]) / (bbox[2] - bbox[0]) * w)) - px0))
                lc = 180.0                                     # within a pixel of the true crossing column
                cuts = [(px0, pc, lon0, lc), (pc, px1, lc, lon1)]
            for qx0, qx1, q0, q1 in cuts:
                if q0 >= 180.0 - 1e-9:
                    q0, q1 = q0 - 360.0, q1 - 360.0
                params = {"SERVICE": "WMS", "REQUEST": "GetMap", "VERSION": "1.1.1", "SRS": "EPSG:4326",
                          "FORMAT": "image/jpeg", "LAYERS": layer, "BBOX": f"{q0},{lat0},{min(q1, 180.0)},{lat1}",
                          "WIDTH": qx1 - qx0, "HEIGHT": py1 - py0}
                if time:
                    params["TIME"] = time
                for attempt in range(6):
                    try:
                        r = requests.get(GIBS_WMS, params=params, headers=HEADERS, timeout=180)
                        r.raise_for_status()
                        piece = Image.open(io.BytesIO(r.content)).convert("RGB")
                        break
                    except Exception as e:
                        if attempt == 5:
                            raise
                        print(f"[GIS] NASA imagery retry {attempt + 1} ({str(e)[:60]})")
                        _t.sleep(4 * (attempt + 1))
                out.paste(piece, (qx0, py0))
    return out


def _nasa_tile(bbox, px):
    """Blue Marble colour (cloud-free, with sea) carrying Landsat WELD detail: out = BM_low + (WELD - WELD_low).
    Strip seams and haze in WELD disappear into Blue Marble's even colour; where WELD has no data, Blue Marble shows."""
    from PIL import Image
    from scipy import ndimage
    w = px
    h = max(64, int(px * (bbox[3] - bbox[1]) / (bbox[2] - bbox[0]) / math.cos(math.radians((bbox[1] + bbox[3]) / 2))))
    # equal ground distance per pixel is handled by the renderer's extent; keep the lon/lat grid square in degrees
    h = max(64, int(px * (bbox[3] - bbox[1]) / (bbox[2] - bbox[0])))
    bm = np.asarray(_gibs_image("BlueMarble_NextGeneration", bbox, w, h)).astype(np.float32)
    deg_per_px = (bbox[2] - bbox[0]) / w
    if deg_per_px > 0.004:                               # coarser than ~450 m: Blue Marble alone is the right detail
        return Image.fromarray(np.clip(bm, 0, 255).astype(np.uint8))
    weld = np.asarray(_gibs_image("Landsat_WELD_CorrectedReflectance_TrueColor_Global_Annual", bbox, w, h,
                                  time="2000-12-01")).astype(np.float32)
    sigma = max(2.0, 0.006 / deg_per_px)                  # ~600 m: below it detail, above it Blue Marble colour
    low = lambda a: np.stack([ndimage.gaussian_filter(a[..., c], sigma) for c in range(3)], axis=2)
    valid = (weld.max(axis=2) > 12).astype(np.float32)
    valid = ndimage.gaussian_filter(ndimage.binary_erosion(valid, iterations=4).astype(np.float32), 3)[..., None]
    detail = (weld - low(weld)) * 1.15
    out = low(bm) + detail * valid + (bm - low(bm)) * (1 - valid)
    return Image.fromarray(np.clip(out, 0, 255).astype(np.uint8))


def fetch_satellite_nasa(story, gis_dir):
    """Several imagery tiles: one over the whole film, plus finer ones where the camera goes close
    (story meta "satellite_tiles": [{"bbox": [...], "px": 5000, "always"?}, ...]; `always`: a tile that extends the
    base beyond its edge, drawn on every view, not only close ones)."""
    tiles = [{"bbox": project_extent(story), "px": 6000}] + list(story["meta"].get("satellite_tiles", []))
    for k, t in enumerate(tiles):
        out_jpg, out_json = os.path.join(gis_dir, f"satellite_{k}.jpg"), os.path.join(gis_dir, f"satellite_{k}.json")
        if os.path.exists(out_jpg) and os.path.exists(out_json):
            continue
        print(f"[GIS] NASA imagery tile {k + 1}/{len(tiles)}: {t['bbox']} at {t['px']} px...")
        img = _nasa_tile(t["bbox"], t["px"])
        img.save(out_jpg, quality=92)
        with open(out_json, "w", encoding="utf-8") as f:
            json.dump({"extent": t["bbox"], "order": k, "always": bool(t.get("always")),
                       "source": "NASA Blue Marble Next Generation; NASA/USGS Landsat WELD (public domain), via NASA GIBS"}, f)
    print("[GIS] NASA imagery ready")


def fetch_satellite_sentinel(story, gis_dir):
    """Sharp 10 m tiles from locally downloaded Sentinel-2 true-colour images (meta "sentinel": {"scenes":
    [{"path", "epsg", "transform"}], "tiles": [{"bbox", "res_deg", "scenes"?, "max_view"?}], "year"}), reprojected
    from UTM to the
    lon/lat grid and saved as satellite_s{k}.jpg/json; drawn over the coarser NASA base. A tile's "scenes" lists the
    scene indices it is made from (Wheeler Field: a cloud-free scene only); "max_view" (degrees of view width) keeps
    a close-up tile for close views only, so wide shots made before it existed do not change."""
    cfg = story["meta"].get("sentinel")
    if not cfg:
        return
    import numpy as np
    from PIL import Image
    from pyproj import Transformer
    from scipy.ndimage import map_coordinates
    Image.MAX_IMAGE_PIXELS = None
    todo = []
    for k, t in enumerate(cfg["tiles"]):
        out_jpg, out_json = os.path.join(gis_dir, f"satellite_s{k}.jpg"), os.path.join(gis_dir, f"satellite_s{k}.json")
        if not (os.path.exists(out_jpg) and os.path.exists(out_json)):
            todo.append((k, t, out_jpg, out_json))
    if not todo:
        return
    outs = {}
    for k, t, _, _ in todo:
        b, r = t["bbox"], t["res_deg"]
        outs[k] = np.zeros((int(round((b[3] - b[1]) / r)), int(round((b[2] - b[0]) / r)), 3), np.uint8)
    for si, sc in enumerate(cfg["scenes"]):
        mine = [x for x in todo if si in x[1].get("scenes", range(len(cfg["scenes"])))]
        if not mine:                    # a tile may name the scenes it is made from (a cloud-free one for a close-up)
            continue
        print(f"[GIS] Sentinel-2: reading {os.path.basename(sc['path'])}...")
        img = np.asarray(Image.open(sc["path"]).convert("RGB"))
        has = (img.max(axis=2) > 0).astype(np.float32)      # where the scene has data (swath edges are empty)
        a, _, x0, _, e, y0 = sc["transform"][:6]
        tr = Transformer.from_crs("EPSG:4326", f"EPSG:{sc['epsg']}", always_xy=True)
        for k, t, _, _ in mine:
            b, r = t["bbox"], t["res_deg"]
            out = outs[k]
            hgt, wid = out.shape[:2]
            lons = b[0] + (np.arange(wid) + 0.5) * r

            def blocks():
                for j0 in range(0, hgt, 400):
                    j1 = min(hgt, j0 + 400)
                    lats = b[3] - (np.arange(j0, j1) + 0.5) * r
                    LON, LAT = np.meshgrid(lons, lats)
                    x, y = tr.transform(np.where(LON > 180.0, LON - 360.0, LON), LAT)
                    col = (x - x0) / a - 0.5
                    row = (y - y0) / e - 0.5
                    inside = (col >= 0) & (col <= img.shape[1] - 1) & (row >= 0) & (row <= img.shape[0] - 1)
                    if inside.any():
                        # no pixel blended with the empty edge of a swath (it drew a dark seam line)
                        inside &= map_coordinates(has, [row, col], order=1, mode="nearest") > 0.999
                        yield out[j0:j1], inside, [map_coordinates(img[..., c], [row, col], order=1, mode="nearest")
                                                   for c in range(3)]

            # scenes after the first fill only what is still empty, at the first scene's brightness: a gain per
            # channel from the overlap (Pearl Harbor, Dec 2026: a 2023 and a 2026 scene met in a visible seam)
            gain = [1.0, 1.0, 1.0]
            if si > min(t.get("scenes", [0])):
                sums = np.zeros((2, 3))
                for block, inside, vals in blocks():
                    for c in range(3):
                        both = inside & (block[..., c] > 0) & (vals[c] > 0)
                        sums[0, c] += block[..., c][both].sum()
                        sums[1, c] += vals[c][both].sum()
                gain = [float(np.clip(sums[0, c] / sums[1, c], 0.6, 1.6)) if sums[1, c] > 0 else 1.0 for c in range(3)]
                if sums[1].sum() > 0:
                    print(f"[GIS] Sentinel-2 tile {k}: matched to the first scene (gain {gain[0]:.2f} {gain[1]:.2f} {gain[2]:.2f})")
            for block, inside, vals in blocks():
                for c in range(3):
                    v = np.clip(vals[c] * gain[c], 1, 255).astype(np.uint8) if gain[c] != 1.0 else vals[c]
                    fill = inside & (block[..., c] == 0) & (vals[c] > 0)
                    block[..., c][fill] = v[fill]
        del img
    year = cfg.get("year", "")
    for k, t, out_jpg, out_json in todo:
        Image.fromarray(outs[k]).save(out_jpg, quality=92)
        with open(out_json, "w", encoding="utf-8") as f:
            json.dump({"extent": t["bbox"], "source": f"Copernicus Sentinel-2 {year} (modified)",
                       **({"max_view": t["max_view"]} if t.get("max_view") else {})}, f)
        print(f"[GIS] Sentinel-2 tile saved: {out_jpg} ({outs[k].shape[1]}x{outs[k].shape[0]} px)")


def fetch_satellite(story, gis_dir):
    """Aerial imagery over the film's whole extent, sharp enough for its closest camera view
    (about 1.25 image pixels per screen pixel), stitched from chunks into satellite.jpg (lon/lat grid)."""
    if story["meta"].get("map_style") != "satellite":
        return
    if story["meta"].get("satellite_source") == "nasa":
        fetch_satellite_nasa(story, gis_dir)
        return fetch_satellite_sentinel(story, gis_dir)
    out_jpg, out_json = os.path.join(gis_dir, "satellite.jpg"), os.path.join(gis_dir, "satellite.json")
    if os.path.exists(out_jpg) and os.path.exists(out_json):
        return
    from PIL import Image
    from engine.geo import fit_aspect
    ext = project_extent(story)
    widths = [fit_aspect(b["camera_bbox"])[2] - fit_aspect(b["camera_bbox"])[0] for b in story["beats"]]
    deg_per_px = min(widths) / (1920 * 1.25)
    w = int((ext[2] - ext[0]) / deg_per_px)
    h = int((ext[3] - ext[1]) / deg_per_px)
    k = max(1.0, max(w, h) / SAT_MAX_PX)
    w, h = int(w / k), int(h / k)
    mosaic = Image.new("RGB", (w, h))
    piece_dir = os.path.join(gis_dir, "sat_pieces")          # finished pieces survive a failed run
    os.makedirs(piece_dir, exist_ok=True)
    nx, ny = math.ceil(w / SAT_CHUNK), math.ceil(h / SAT_CHUNK)
    print(f"[GIS] Aerial imagery: {w}x{h} px in {nx * ny} pieces...")
    for j in range(ny):
        for i in range(nx):
            px0, px1 = i * SAT_CHUNK, min(w, (i + 1) * SAT_CHUNK)
            py0, py1 = j * SAT_CHUNK, min(h, (j + 1) * SAT_CHUNK)
            lon0 = ext[0] + px0 / w * (ext[2] - ext[0])
            lon1 = ext[0] + px1 / w * (ext[2] - ext[0])
            lat1 = ext[3] - py0 / h * (ext[3] - ext[1])
            lat0 = ext[3] - py1 / h * (ext[3] - ext[1])
            params = {"bbox": f"{lon0},{lat0},{lon1},{lat1}", "bboxSR": 4326, "imageSR": 4326,
                      "size": f"{px1 - px0},{py1 - py0}", "format": "jpg", "f": "image"}
            cached = os.path.join(piece_dir, f"{w}x{h}_{i}_{j}.jpg")
            if os.path.exists(cached):
                piece = Image.open(cached).convert("RGB")
            else:
                for attempt in range(6):
                    try:
                        r = requests.get(NAIP_URL, params=params, headers=HEADERS, timeout=180)
                        r.raise_for_status()
                        piece = Image.open(io.BytesIO(r.content)).convert("RGB")
                        piece.save(cached, quality=95)
                        break
                    except Exception as e:
                        if attempt == 5:
                            raise
                        print(f"[GIS] Aerial piece {i},{j} retry {attempt + 1} ({str(e)[:60]})")
                        import time
                        time.sleep(4 * (attempt + 1))
            mosaic.paste(piece.resize((px1 - px0, py1 - py0)), (px0, py0))
    mosaic.save(out_jpg, quality=92)
    import shutil
    shutil.rmtree(piece_dir, ignore_errors=True)
    with open(out_json, "w", encoding="utf-8") as f:
        json.dump({"extent": ext, "source": "USGS National Map, USGSNAIPImagery (public domain)"}, f)
    print(f"[GIS] Aerial imagery saved: {out_jpg}")


def fetch_gis_for_project(project_slug, force=False):
    story_path = os.path.join("projects", project_slug, "story.json")
    gis_dir = os.path.join("projects", project_slug, "gis")
    os.makedirs(gis_dir, exist_ok=True)
    with open(story_path, "r", encoding="utf-8") as f:
        story = json.load(f)

    if force:
        for name in ("natural_earth.geojson", "minimap.geojson", "local_features.geojson", "elevation.npz",
                     "satellite.jpg", "satellite.json"):
            p = os.path.join(gis_dir, name)
            if os.path.exists(p):
                os.remove(p)

    steps = [("Natural Earth", fetch_natural_earth), ("OpenStreetMap", fetch_osm_local), ("elevation", fetch_elevation),
             ("aerial imagery", fetch_satellite)]
    for label, step in steps:
        try:
            step(story, gis_dir)
        except Exception as e:
            print(f"[GIS] WARNING: {label} download failed ({e}). The map will render without it; run again to retry.")


if __name__ == "__main__":
    parser = argparse.ArgumentParser()
    parser.add_argument("--project", required=True, help="Project folder slug inside projects/")
    parser.add_argument("--force", action="store_true", help="Delete cached map data for this project and download it again")
    args = parser.parse_args()
    fetch_gis_for_project(args.project, force=args.force)
