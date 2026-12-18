"""
Era Overlay Layer 1 (Base Relief) and the regional minimap, drawn from the real data that
gis_fetcher.py caches in projects/<slug>/gis/. Missing files are skipped, never faked.
"""
import os
import json
import math
import numpy as np
import matplotlib.patheffects as pe
from matplotlib.path import Path
from matplotlib.patches import PathPatch, Rectangle
from matplotlib.collections import LineCollection
from matplotlib.colors import LightSource, to_rgb
from shapely.geometry import shape, box, Point
from shapely.strtree import STRtree
from shapely.geometry.polygon import orient
from shapely.ops import linemerge
from PIL import Image

from engine.geo import span_km

FRAME_W, FRAME_H = 1920, 1080
LOCAL_DETAIL_MAX_SPAN = 0.6
RIVERS_ONLY_MAX_SPAN = 4.0

# Top-right minimap: card (x0, y0, x1, y1) and the map inside it (x, y, width, height), in frame pixels
MINIMAP_PANEL = (1556, 852, 1896, 1056)
MINIMAP_MAP = (1566, 878, 320, 168)
# Soft country tints keyed by Natural Earth's mapcolor7 (1-7), so neighbouring countries differ
MINIMAP_TINTS = {1: "#EAD7A0", 2: "#C9DFAE", 3: "#F0C9A6", 4: "#D6C8E6", 5: "#B9DAD2", 6: "#F1E0AE", 7: "#DCC3A8"}

# HUD card rectangles in frame pixels (x0, y0, x1, y1; origin bottom-left) that labels must avoid
HUD_KEEP_OUT = [(22, 784, 424, 1056), (1552, 848, 1900, 1060), (1454, 22, 1896, 199), (532, 20, 1388, 161)]

_GIS_CACHE = {}
_RIVER_MEMORY = {}   # river name -> position along the river used on the previous frame


def _read_features(path):
    if not os.path.exists(path):
        return []
    with open(path, "r", encoding="utf-8") as f:
        return json.load(f).get("features", [])


def load_gis(gis_dir):
    """Loads and caches one project's base-map data (once per worker process)."""
    if gis_dir in _GIS_CACHE:
        return _GIS_CACHE[gis_dir]
    g = {"ne_land": [], "ne_lakes": [], "ne_rivers": [], "osm_rivers": [], "osm_water": [], "osm_woods": [],
         "mini_countries": [], "mini_lakes": [], "mini_rivers": [], "mini_cities": [], "elev": None, "sources": set()}
    if gis_dir:
        for f in _read_features(os.path.join(gis_dir, "natural_earth.geojson")):
            p, geom = f["properties"], shape(f["geometry"])
            g["sources"].add("ne")
            if p["layer"] == "land":
                g["ne_land"].append(geom)
            elif p["layer"] == "lake":
                g["ne_lakes"].append(geom)
            elif p["layer"] == "river":
                g["ne_rivers"].append((geom, p.get("name"), p.get("scalerank") or 6))
        for f in _read_features(os.path.join(gis_dir, "local_features.geojson")):
            p, geom = f["properties"], shape(f["geometry"])
            g["sources"].add("osm")
            if p["layer"] == "river":
                g["osm_rivers"].append((geom, p.get("name"), p.get("kind") or "stream"))
            elif p["layer"] == "water":
                if not _modern_basin(geom):
                    g["osm_water"].append(geom)
            elif p["layer"] == "wood":
                g["osm_woods"].append(geom)
        for f in _read_features(os.path.join(gis_dir, "minimap.geojson")):
            p, geom = f["properties"], shape(f["geometry"])
            if p["layer"] == "country":
                g["mini_countries"].append((geom, p.get("name"), p.get("label_x"), p.get("label_y"),
                                            p.get("labelrank") or 9, p.get("mapcolor7") or 1))
            elif p["layer"] == "lake":
                g["mini_lakes"].append(geom)
            elif p["layer"] == "river":
                g["mini_rivers"].append((geom, p.get("scalerank") or 9))
            elif p["layer"] == "city":
                g["mini_cities"].append((geom, p.get("name"), p.get("scalerank") or 9, p.get("featurecla") or ""))
        tiles = []
        for fn in sorted(os.listdir(gis_dir)):
            if fn.startswith("satellite") and fn.endswith(".json") and os.path.exists(os.path.join(gis_dir, fn[:-5] + ".jpg")):
                meta = json.load(open(os.path.join(gis_dir, fn), encoding="utf-8"))
                tiles.append({"path": os.path.join(gis_dir, fn[:-5] + ".jpg"), "extent": meta["extent"],
                              "source": meta.get("source", ""), "max_view": meta.get("max_view"),
                              "always": meta.get("always", False)})
        if tiles:
            # coarse (largest) first, so finer tiles are drawn on top
            tiles.sort(key=lambda t: -(t["extent"][2] - t["extent"][0]) * (t["extent"][3] - t["extent"][1]))
            g["sat_tiles"] = tiles
            g["sat_path"], g["sat_extent"] = tiles[0]["path"], tiles[0]["extent"]
            g["sat_source"] = tiles[0]["source"]
            g["sat_sources"] = " ".join(t["source"] for t in tiles)
            g["sources"].add("sat")
        elev_path = os.path.join(gis_dir, "elevation.npz")
        if os.path.exists(elev_path):
            g["elev_path"] = elev_path      # hillshade is prepared on first use (frames over a base map never need it)
            g["sources"].add("elev")
    _GIS_CACHE[gis_dir] = g
    return g


def _prepare_relief(elev, lons, lats):
    """Precomputes a hillshade overlay (RGBA) and a contour interval for the whole extent."""
    mid_lat = float(np.mean(lats))
    cell_x = abs(lons[1] - lons[0]) * 111320.0 * math.cos(math.radians(mid_lat))
    cell_y = abs(lats[1] - lats[0]) * 111320.0
    relief = float(elev.max() - elev.min())
    # Gentle battlefields (tens of metres) need more exaggeration than mountain campaigns
    vert_exag = float(np.clip(400.0 / max(relief, 1.0), 1.0, 6.0))
    shade = LightSource(azdeg=315, altdeg=45).hillshade(elev, vert_exag=vert_exag, dx=cell_x, dy=cell_y)
    flat = math.sin(math.radians(45))
    rgba = np.zeros(elev.shape + (4,), dtype=np.float32)
    dark = np.clip((flat - shade) / flat, 0, 1)
    light = np.clip((shade - flat) / (1 - flat), 0, 1)
    rgba[..., :3] = np.where((shade < flat)[..., None], to_rgb("#5E5038"), to_rgb("#FFFDF5"))
    rgba[..., 3] = np.where(shade < flat, dark * 0.55, light * 0.40)

    interval = 1000
    for step in (1, 2, 5, 10, 20, 25, 50, 100, 200, 250, 500, 1000):
        if relief / step <= 14:
            interval = step
            break
    return {"elev": elev, "lons": lons, "lats": lats, "rgba": rgba, "interval": interval}


def _poly_path(geoms):
    """One compound matplotlib Path for many (Multi)Polygons, holes included."""
    verts, codes = [], []
    for geom in geoms:
        polys = geom.geoms if geom.geom_type in ("MultiPolygon", "GeometryCollection") else [geom]
        for poly in polys:
            if poly.geom_type != "Polygon" or poly.is_empty:
                continue
            poly = orient(poly, 1.0)
            for ring in [poly.exterior] + list(poly.interiors):
                pts = np.asarray(ring.coords)
                if len(pts) < 3:
                    continue
                verts.append(pts)
                c = np.full(len(pts), Path.LINETO)
                c[0], c[-1] = Path.MOVETO, Path.CLOSEPOLY
                codes.append(c)
    if not verts:
        return None
    return Path(np.concatenate(verts), np.concatenate(codes))


def _lines(geoms):
    out = []
    for geom in geoms:
        parts = geom.geoms if geom.geom_type.startswith("Multi") else [geom]
        out.extend(np.asarray(p.coords) for p in parts if p.geom_type == "LineString" and len(p.coords) >= 2)
    return out


def _modern_basin(geom):
    """Small near-perfect rectangles in OSM water (swimming pools, tanks, settling basins) are modern and
    read on screen as stray blue boxes, so they are left off the historical map."""
    try:
        if geom.is_empty or geom.area > 4e-6:          # roughly 150 x 200 m; real ponds and lakes stay
            return False
        rect = geom.minimum_rotated_rectangle
        return rect.area > 0 and geom.area / rect.area > 0.85
    except Exception:
        return False


def _visible(gis, key, view_box):
    """Items of gis[key] (geometries, or tuples starting with one) that touch the view, via a cached spatial index."""
    trees = gis.setdefault("_trees", {})
    if key not in trees:
        items = gis[key]
        trees[key] = STRtree([it[0] if isinstance(it, tuple) else it for it in items]) if items else None
    if trees[key] is None:
        return []
    return [gis[key][i] for i in sorted(trees[key].query(view_box, predicate="intersects"))]


def draw_base_relief(ax, view, palette, gis, obstacles_px):
    """Layer 1: sea/land, hillshade, contours, woods, lakes and rivers with labels."""
    draw_base_geometry(ax, view, palette, gis)
    return draw_river_labels(ax, view, palette, gis, obstacles_px)


def _uses_osm(gis, style_span):
    return bool(gis["osm_rivers"] or gis["osm_water"]) and style_span <= RIVERS_ONLY_MAX_SPAN


def draw_river_labels(ax, view, palette, gis, obstacles_px, style_view=None):
    """Italic river names for the visible rivers (drawn per frame, so they keep their size at every zoom)."""
    sv = style_view or view
    vb = box(*view)
    named = {}
    if _uses_osm(gis, max(sv[2] - sv[0], sv[3] - sv[1])):
        for gm, name, kind in _visible(gis, "osm_rivers", vb):
            if name:
                named.setdefault(name, []).append(gm)
    else:
        for gm, name, rank in _visible(gis, "ne_rivers", vb):
            if name:
                named.setdefault(name, []).append(gm)
    return _label_rivers(ax, view, named, palette, obstacles_px)


def draw_base_geometry(ax, view, palette, gis, style_view=None):
    """Sea/land, hillshade, contours, woods, lakes, rivers. `style_view` (default: view) is the camera view
    whose scale sets line widths and detail level; a pre-drawn base map passes its closest camera view."""
    min_lon, min_lat, max_lon, max_lat = view
    vb = box(*view)
    sv = style_view or view
    span = max(sv[2] - sv[0], sv[3] - sv[1])
    land_col = palette["parchment_land"]
    water_col = palette["water_fill"]

    if gis.get("sat_path"):
        _draw_satellite(ax, view, palette, gis, sv)
        return

    # Sea background + land polygons (or plain parchment when the extent has no Natural Earth data)
    if gis["ne_land"]:
        ax.add_patch(Rectangle((min_lon, min_lat), max_lon - min_lon, max_lat - min_lat, facecolor=water_col, zorder=0))
        path = _poly_path(_visible(gis, "ne_land", vb))
        if path is not None:
            ax.add_artist(PathPatch(path, facecolor=land_col, edgecolor=palette["coastline_stroke"], linewidth=1.0, zorder=0.1))
    else:
        ax.add_patch(Rectangle((min_lon, min_lat), max_lon - min_lon, max_lat - min_lat, facecolor=land_col, zorder=0))

    # Hillshade and contour lines from real elevation
    if gis["elev"] is None and gis.get("elev_path"):
        d = np.load(gis["elev_path"])
        gis["elev"] = _prepare_relief(d["elevation"], d["lons"], d["lats"])
    rel = gis["elev"]
    if rel is not None:
        lons, lats = rel["lons"], rel["lats"]
        ci = np.where((lons >= min_lon) & (lons <= max_lon))[0]
        ri = np.where((lats >= min_lat) & (lats <= max_lat))[0]
        if len(ci) > 3 and len(ri) > 3:
            # Only the visible part of the hillshade, thinned to about 1.25x screen resolution
            c0, c1 = max(0, ci[0] - 2), min(len(lons) - 1, ci[-1] + 2)
            r0, r1 = max(0, ri[0] - 2), min(len(lats) - 1, ri[-1] + 2)
            k = max(1, (c1 - c0) // max(2400, int(ax.figure.bbox.width * 1.25)))
            ax.imshow(rel["rgba"][r0:r1 + 1:k, c0:c1 + 1:k], extent=(lons[c0], lons[c1], lats[r1], lats[r0]),
                      origin="upper", interpolation="bilinear", zorder=0.2, aspect="auto")
            stride = max(1, len(ci) // max(500, int(ax.figure.bbox.width / 3)))
            sub = rel["elev"][ri[0]:ri[-1] + 1:stride, ci[0]:ci[-1] + 1:stride]
            step = rel["interval"]
            levels = np.arange(math.floor(sub.min() / step) * step, sub.max() + step, step)
            if len(levels) >= 2:
                ax.contour(lons[ci[0]:ci[-1] + 1:stride], lats[ri[0]:ri[-1] + 1:stride], sub, levels=levels,
                           colors=palette.get("contour_stroke", "#C9BC9C"), linewidths=0.45, alpha=0.45, zorder=0.3)

    use_osm = _uses_osm(gis, span)

    # Woods: pale green fill with a dotted texture
    woods = _visible(gis, "osm_woods", vb) if span <= LOCAL_DETAIL_MAX_SPAN else []
    path = _poly_path(woods)
    if path is not None:
        ax.add_artist(PathPatch(path, facecolor=palette.get("woods_fill", "#DCE0C4"), edgecolor=palette.get("woods_dots", "#AEBB8E"),
                               hatch="....", linewidth=0, zorder=0.4))

    # Lakes and ponds
    lakes = _visible(gis, "osm_water" if use_osm else "ne_lakes", vb)
    path = _poly_path(lakes)
    if path is not None:
        ax.add_artist(PathPatch(path, facecolor=water_col, edgecolor=palette.get("river_casing", "#2E6E9C"), linewidth=0.9, zorder=0.5))

    # Rivers and streams: cartographically widened so they read on screen, each with a darker edge
    river_col = palette["river_stroke"]
    casing_col = palette.get("river_casing", "#2E6E9C")
    strokes = []   # (segments, width)
    # Thinner water lines as the camera pulls back, so wide shots are not a tangle of heavy blue
    zoom_k = float(np.clip((16.0 / max(span_km(sv), 0.1)) ** 0.6, 0.45, 1.3))
    if use_osm:
        def width_class(name, kind):
            if kind in ("river", "canal"):
                return kind
            return "named_stream" if name else "stream"
        widths = {"river": 5.0, "canal": 3.6, "named_stream": 2.6, "stream": 1.0}
        in_view = _visible(gis, "osm_rivers", vb)
        for cls, lw in widths.items():
            segs = _lines([gm for gm, nm, k in in_view if width_class(nm, k) == cls])
            if segs:
                strokes.append((segs, max(0.6, lw * zoom_k)))
    else:
        for gm, name, rank in _visible(gis, "ne_rivers", vb):
            strokes.append((_lines([gm]), max(1.8, 5.5 - 0.3 * float(rank))))
    for segs, lw in strokes:
        # Minor unnamed streams get only a hairline edge so they stay in the background
        edge = 1.4 if lw >= 2 else 0.5
        ax.add_collection(LineCollection(segs, colors=casing_col, linewidths=lw + edge, capstyle="round", joinstyle="round", zorder=0.6))
    for segs, lw in strokes:
        ax.add_collection(LineCollection(segs, colors=river_col, linewidths=lw, capstyle="round", joinstyle="round", zorder=0.65))


def _grade_satellite(path, grade):
    img = Image.open(path).convert("RGB")
    a = np.asarray(img).astype(np.float32) / 255.0
    grey = a.mean(axis=2, keepdims=True)
    if grade == "natural":                             # true colour, graded down so the overlays lead
        a = grey + (a - grey) * 0.95                  # true colour at full brightness, a touch of contrast
        a = np.clip((a - 0.5) * 1.06 + 0.53, 0, 1) * 0.84   # a little darker so the figures and labels lead
    elif grade == "vintage":                           # toned like an old aerial print, in the channel's parchment
        tone = np.array([1.10, 1.00, 0.80], dtype=np.float32)
        a = np.clip(grey * tone * 1.02, 0, 1) * 0.82 + a * 0.18
        a = np.clip((a - 0.5) * 1.18 + 0.52, 0, 1)
    elif grade == "slate":                             # near-monochrome slate: the modern city sinks, relief leads
        a = grey + (a - grey) * 0.15
        a = np.clip((a - 0.5) * 0.9 + 0.5, 0, 1) * 0.42 * np.array([0.94, 0.98, 1.06], dtype=np.float32)
    elif grade == "ocean" and os.path.basename(path).startswith("satellite_s"):
        # Sentinel-2 close-ups keep their own water (cloud shadows would turn sea-blue): the "natural" grade
        a = grey + (a - grey) * 0.95
        a = np.clip((a - 0.5) * 1.06 + 0.53, 0, 1) * 0.86
    elif grade == "ocean":                             # natural, with the open sea lifted to a readable deep blue
        # (Pearl Harbor, Dec 2026: NASA's ocean is near-black, so a Pacific map read as a black screen on a phone,
        # and Landsat tiles' empty sea showed as boxes; the darkest pixels are pulled to one deep-sea colour)
        a = grey + (a - grey) * 0.95
        a = np.clip((a - 0.5) * 1.06 + 0.53, 0, 1) * 0.86
        sea = np.array([0.075, 0.19, 0.31], dtype=np.float32)
        t = np.clip((a.max(axis=2, keepdims=True) - 0.10) / 0.16, 0, 1)
        t = t * t * (3 - 2 * t)
        # only water-coloured pixels (blue at least as strong as red and green, or no data): dark forest stays green
        hue = np.clip((a[..., 2:3] - np.maximum(a[..., 0:1], a[..., 1:2]) + 0.02) / 0.03, 0, 1)
        t = 1 - (1 - t) * hue
        a = sea * (1 - t) + a * t
    else:                                              # "dark": calmer and darker so overlays pop
        a = grey + (a - grey) * 0.82
        a = np.clip((a - 0.5) * 1.06 + 0.5, 0, 1) * 0.80
    return (a * 255).astype(np.uint8)


def _satellite_image(gis, path=None):
    """An aerial tile, graded once (a touch darker and calmer so armies and labels stand out) and kept on disk
    as a memory-mapped array next to the JPG, so parallel workers share one copy instead of each holding its own."""
    grade = gis.get("sat_grade", "dark")
    path = path or gis["sat_path"]
    cache = gis.setdefault("_sat_cache", {})
    if (path, grade) not in cache:
        npy = f"{path}.{grade}.npy"
        if not (os.path.exists(npy) and os.path.getmtime(npy) >= os.path.getmtime(path)):
            tmp = f"{npy}.{os.getpid()}.tmp"
            with open(tmp, "wb") as f:
                np.save(f, _grade_satellite(path, grade))
            try:
                os.replace(tmp, npy)
            except PermissionError:                    # another worker already has it open (Windows): use theirs
                os.remove(tmp)
        cache[(path, grade)] = np.load(npy, mmap_mode="r")
    return cache[(path, grade)]


def _land_mask(gis, path, extent, shape):
    """0..1 land mask (Natural Earth land, buffered about 2 km so harbours and lagoons stay in, soft edge) on a tile's pixel grid, computed once and
    kept as a memory-mapped array next to the tile. The "ocean" grade draws finer NASA tiles over land only, so
    their empty or speckled sea never shows as boxes over the base tile's sea."""
    cache = gis.setdefault("_land_cache", {})
    if path not in cache:
        npy = f"{path}.land.npy"
        if not (os.path.exists(npy) and os.path.getmtime(npy) >= os.path.getmtime(path)):
            from PIL import ImageDraw, ImageFilter
            h, w = shape
            e0, e1, e2, e3 = extent
            m = Image.new("L", (w, h), 0)
            d = ImageDraw.Draw(m)
            tile_box = box(e0, e1, e2, e3)
            for g in gis["ne_land"]:
                if not g.intersects(tile_box):
                    continue
                g = g.buffer(0.02).intersection(tile_box)
                for poly in getattr(g, "geoms", [g]):
                    if poly.geom_type != "Polygon" or poly.is_empty:
                        continue
                    xy = np.asarray(poly.exterior.coords)
                    px = [((x - e0) / (e2 - e0) * w, (e3 - y) / (e3 - e1) * h) for x, y in xy]
                    d.polygon(px, fill=255)
            m = m.filter(ImageFilter.GaussianBlur(max(1.0, w / (e2 - e0) * 0.006)))
            tmp = f"{npy}.{os.getpid()}.tmp"
            with open(tmp, "wb") as f:
                np.save(f, np.asarray(m, dtype=np.uint8))
            try:
                os.replace(tmp, npy)
            except PermissionError:
                os.remove(tmp)
        cache[path] = np.load(npy, mmap_mode="r")
    return cache[path]


def prepare_satellite_tiles(gis_dir, grade):
    """Grades every aerial tile once, before parallel workers start, so they only ever open finished files."""
    gis = load_gis(gis_dir)
    gis["sat_grade"] = grade
    for n, tile in enumerate(gis.get("sat_tiles") or ([{"path": gis["sat_path"]}] if gis.get("sat_path") else [])):
        img = _satellite_image(gis, tile["path"])
        if grade == "ocean" and n > 0:
            _land_mask(gis, tile["path"], tile["extent"], img.shape[:2])
    gis.pop("_sat_cache", None)


def _draw_satellite(ax, view, palette, gis, style_view):
    """Aerial imagery base (modern landscape) with the named streams drawn on top so the water reads."""
    min_lon, min_lat, max_lon, max_lat = view
    ax.add_patch(Rectangle((min_lon, min_lat), max_lon - min_lon, max_lat - min_lat, facecolor="#13304F" if gis.get("sat_grade") == "ocean" else "#1B1F1A", zorder=0))
    base_ppd = None
    for n, tile in enumerate(gis.get("sat_tiles") or [{"path": gis["sat_path"], "extent": gis["sat_extent"]}]):
        e0, e1, e2, e3 = tile["extent"]
        if e2 < min_lon or e0 > max_lon or e3 < min_lat or e1 > max_lat:
            continue
        # a finer tile only helps when it is sharper than what is already drawn for this view
        img = _satellite_image(gis, tile["path"])
        h, w = img.shape[:2]
        c0 = max(0, int((min_lon - e0) / (e2 - e0) * w) - 2)
        c1 = min(w, int((max_lon - e0) / (e2 - e0) * w) + 2)
        r0 = max(0, int((e3 - max_lat) / (e3 - e1) * h) - 2)
        r1 = min(h, int((e3 - min_lat) / (e3 - e1) * h) + 2)
        if c1 - c0 > 2 and r1 - r0 > 2:
            # only the pixels on screen, scaled to about screen size before matplotlib sees them (fast, no aliasing)
            k = max(1, (c1 - c0) // 4800)
            sub = Image.fromarray(np.ascontiguousarray(img[r0:r1:k, c0:c1:k]))
            frac_w = (c1 - c0) / w * (e2 - e0) / (max_lon - min_lon)
            frac_h = (r1 - r0) / h * (e3 - e1) / (max_lat - min_lat)
            tw = max(2, min(sub.width, int(round(frac_w * ax.figure.bbox.width * 1.15))))
            th = max(2, min(sub.height, int(round(frac_h * ax.figure.bbox.height * 1.15))))
            if (tw, th) != sub.size:
                sub = sub.resize((tw, th), resample=Image.LANCZOS, reducing_gap=2.0)
            sub = np.asarray(sub)
            ppd = w / (e2 - e0)
            # a tile "covers" the view when it holds nearly all of it (a view reaching a sliver past its edge, e.g.
            # D-Day's Normandy view 0.02 deg south of the sharp base tile, must not let close-up tiles show as boxes)
            ov_w = max(0.0, min(e2, max_lon) - max(e0, min_lon))
            ov_h = max(0.0, min(e3, max_lat) - max(e1, min_lat))
            covers = ov_w * ov_h >= 0.9 * (max_lon - min_lon) * (max_lat - min_lat)
            if n == 0:
                base_ppd = ppd                            # pixels per degree of the coarse base tile
            else:
                # a finer tile fades in only as the view needs more detail than the sharpest tile already drawn
                # under the whole view holds, so wide shots never show its edge and zooming in never pops
                need_ppd = ax.figure.bbox.width / (max_lon - min_lon)
                zoom_a = float(np.clip((need_ppd / base_ppd - 0.9) / 0.6, 0, 1)) if base_ppd else 1.0
                if (gis.get("sentinel_prefer") and gis.get("sat_grade") == "ocean"
                        and os.path.basename(tile["path"]).startswith("satellite_s")):
                    # cloud-free Sentinel-2 over land whenever the tile is a fair size on screen (Pearl Harbor: the
                    # NASA Oahu tile has clouds); the land mask keeps its edges out at sea, so no box shows
                    on_screen = (e2 - e0) / (max_lon - min_lon)
                    zoom_a = max(zoom_a, float(np.clip((on_screen - 0.08) / 0.12, 0, 1)))
                if tile.get("always"):              # a tile extending the base past its edge (Pearl Harbor: the US East)
                    zoom_a = 1.0
                if tile.get("max_view"):            # a close-up-only tile fades out on wider views
                    mv = float(tile["max_view"])
                    zoom_a *= float(np.clip((1.3 * mv - (max_lon - min_lon)) / (0.3 * mv), 0, 1))
                if covers and base_ppd:
                    base_ppd = max(base_ppd, base_ppd + (ppd - base_ppd) * zoom_a)   # detail now under the whole view
                if zoom_a <= 0.01:
                    continue
                # soft edge measured from the tile's own borders (not the screen's), so it blends into the base
                hh, ww = sub.shape[:2]
                cc = c0 + (np.arange(ww) + 0.5) * (c1 - c0) / ww
                rr = r0 + (np.arange(hh) + 0.5) * (r1 - r0) / hh
                fx = np.minimum(cc, w - cc) / (w * 0.03)
                fy = np.minimum(rr, h - rr) / (h * 0.03)
                alpha = np.clip(np.minimum(fy[:, None], fx[None, :]), 0, 1) * zoom_a
                if gis.get("sat_grade") == "ocean":
                    lm = _land_mask(gis, tile["path"], tile["extent"], (h, w))[r0:r1:k, c0:c1:k]
                    lm = np.asarray(Image.fromarray(np.ascontiguousarray(lm)).resize((ww, hh), Image.BILINEAR))
                    alpha = alpha * (lm.astype(np.float32) / 255.0)
                sub = np.dstack([sub, (alpha * 255).astype(np.uint8)])
            ax.imshow(sub, extent=(e0 + c0 / w * (e2 - e0), e0 + c1 / w * (e2 - e0),
                                   e3 - r1 / h * (e3 - e1), e3 - r0 / h * (e3 - e1)),
                      origin="upper", interpolation="bilinear", zorder=0.2 + n * 0.001, aspect="auto")
    if gis.get("sat_grade") == "slate":
        _draw_slate_relief(ax, view, gis)
    vb = box(*view)
    zoom_k = float(np.clip((16.0 / max(span_km(style_view), 0.1)) ** 0.6, 0.45, 1.3))
    named = [gm for gm, nm, k in _visible(gis, "osm_rivers", vb) if nm or k in ("river", "canal")]
    segs = _lines(named)
    if segs:
        lw = max(1.0, 1.7 * zoom_k)                       # a fine trace over the real water, not a tube
        ax.add_collection(LineCollection(segs, colors="#0E2A40", linewidths=lw + 1.2,
                                         capstyle="round", joinstyle="round", alpha=0.35, zorder=0.6))
        ax.add_collection(LineCollection(segs, colors="#7DB9E8", linewidths=lw,
                                         capstyle="round", joinstyle="round", alpha=0.7, zorder=0.65))


def _slate_relief(gis):
    """Hillshade (light from the north-west, relief exaggerated about 1.75x) and 50-ft contours for the slate
    grade, computed once from the project's elevation data."""
    if "_slate" not in gis:
        gis["_slate"] = None
        if gis.get("elev_path"):
            d = np.load(gis["elev_path"])
            elev, lons, lats = d["elevation"].astype(np.float32), d["lons"], d["lats"]
            mid = float(np.mean(lats))
            cx = abs(lons[1] - lons[0]) * 111320.0 * math.cos(math.radians(mid))
            cy = abs(lats[1] - lats[0]) * 111320.0
            shade = LightSource(azdeg=315, altdeg=40).hillshade(elev, vert_exag=1.75, dx=cx, dy=cy)
            flat = math.sin(math.radians(40))
            rgba = np.zeros(elev.shape + (4,), dtype=np.float32)
            dark = np.clip((flat - shade) / flat, 0, 1)
            light = np.clip((shade - flat) / (1 - flat), 0, 1)
            rgba[..., :3] = np.where((shade < flat)[..., None], np.array([0.02, 0.03, 0.05]), np.array([0.85, 0.90, 1.0]))
            rgba[..., 3] = np.where(shade < flat, dark * 0.75, light * 0.42)
            gis["_slate"] = {"elev": elev, "lons": lons, "lats": lats, "rgba": rgba}
    return gis["_slate"]


def _draw_slate_relief(ax, view, gis):
    rel = _slate_relief(gis)
    if rel is None:
        return
    lons, lats = rel["lons"], rel["lats"]
    ci = np.where((lons >= view[0] - 0.002) & (lons <= view[2] + 0.002))[0]
    ri = np.where((lats >= view[1] - 0.002) & (lats <= view[3] + 0.002))[0]
    if len(ci) < 4 or len(ri) < 4:
        return
    c0, c1, r0, r1 = ci[0], ci[-1] + 1, ri.min(), ri.max() + 1
    flip = lats[0] > lats[-1]
    sub = rel["rgba"][r0:r1, c0:c1]
    ext = (lons[c0], lons[c1 - 1], min(lats[r0], lats[r1 - 1]), max(lats[r0], lats[r1 - 1]))
    ax.imshow(sub, extent=ext, origin="upper" if flip else "lower", interpolation="bilinear", zorder=0.4, aspect="auto")
    step = max(1, (c1 - c0) // 700)                     # contour on at most ~700 columns for speed
    e = rel["elev"][r0:r1:step, c0:c1:step]
    lo, hi = float(e.min()), float(e.max())
    ft = 15.24                                          # 50-foot contour interval
    levels = np.arange(math.ceil(lo / ft) * ft, hi, ft)
    if 1 < len(levels) < 80:
        ax.contour(lons[c0:c1:step], lats[r0:r1:step], e, levels=levels, colors="#C9D6E8", linewidths=0.55,
                   alpha=0.16, zorder=0.45)


def _to_px(view, lon, lat):
    return ((lon - view[0]) / (view[2] - view[0]) * FRAME_W, (lat - view[1]) / (view[3] - view[1]) * FRAME_H)


def _label_rivers(ax, view, named, palette, obstacles_px, max_labels=6):
    """Places italic river names along each river's longest visible stretch, away from towns, units and HUD cards."""
    inner = box(view[0] + (view[2] - view[0]) * 0.06, view[1] + (view[3] - view[1]) * 0.08,
                view[2] - (view[2] - view[0]) * 0.06, view[3] - (view[3] - view[1]) * 0.08)
    candidates = []
    for name, geoms in named.items():
        flat = []
        for g in geoms:                                     # multi-part rivers (Natural Earth) split into parts
            if g.geom_type == "LineString":
                flat.append(g)
            elif g.geom_type == "MultiLineString":
                flat.extend(g.geoms)
        if not flat:
            continue
        merged = linemerge(flat)
        clipped = merged.intersection(inner)
        parts = clipped.geoms if clipped.geom_type.startswith("Multi") or clipped.geom_type == "GeometryCollection" else [clipped]
        parts = [p for p in parts if p.geom_type == "LineString" and not p.is_empty]
        if not parts:
            continue
        best = max(parts, key=lambda p: p.length)
        px_pts = np.array([_to_px(view, x, y) for x, y in best.coords])
        px_len = float(np.sum(np.hypot(np.diff(px_pts[:, 0]), np.diff(px_pts[:, 1]))))
        if px_len >= 200:
            candidates.append((px_len, name, px_pts))

    placed, texts = [], []
    for px_len, name, px_pts in sorted(candidates, reverse=True)[:max_labels * 2]:
        if len(placed) >= max_labels:
            break
        seg = np.hypot(np.diff(px_pts[:, 0]), np.diff(px_pts[:, 1]))
        cum = np.concatenate([[0], np.cumsum(seg)])
        best = None
        fracs = [0.5, 0.375, 0.625, 0.25, 0.75]
        if name in _RIVER_MEMORY:
            fracs.remove(_RIVER_MEMORY[name])
            fracs.insert(0, _RIVER_MEMORY[name])
        for frac in fracs:
            d = frac * cum[-1]
            x, y = np.interp(d, cum, px_pts[:, 0]), np.interp(d, cum, px_pts[:, 1])
            x0, y0 = np.interp(d - 45, cum, px_pts[:, 0]), np.interp(d - 45, cum, px_pts[:, 1])
            x1, y1 = np.interp(d + 45, cum, px_pts[:, 0]), np.interp(d + 45, cum, px_pts[:, 1])
            clear = min([math.hypot(x - ox, y - oy) for ox, oy in obstacles_px + placed] + [999.0])
            hud_hit = any(rx0 - 60 <= x <= rx1 + 60 and ry0 - 20 <= y <= ry1 + 20 for rx0, ry0, rx1, ry1 in HUD_KEEP_OUT)
            if hud_hit:
                continue
            if best is None or clear > best[0]:
                best = (clear, x, y, math.degrees(math.atan2(y1 - y0, x1 - x0)), frac)
            # Keep last frame's spot while it stays clear, so names glide with the river instead of hopping
            if frac == _RIVER_MEMORY.get(name) and clear >= 110:
                best = (clear, x, y, math.degrees(math.atan2(y1 - y0, x1 - x0)), frac)
                break
        if best is None or best[0] < 110:
            continue
        _, x, y, angle, frac = best
        _RIVER_MEMORY[name] = frac
        if angle > 90:
            angle -= 180
        elif angle < -90:
            angle += 180
        # Sit the name just beside the water (on its upper side), not on top of the line
        a = math.radians(angle)
        x, y = x - 14 * math.sin(a), y + 14 * math.cos(a)
        lon = view[0] + x / FRAME_W * (view[2] - view[0])
        lat = view[1] + y / FRAME_H * (view[3] - view[1])
        label = name[0].upper() + name[1:]
        texts.append(ax.text(lon, lat, label, fontsize=15, style="italic",
                color=palette.get("river_label", "#2F6FA3"), rotation=angle, rotation_mode="anchor",
                ha="center", va="center", zorder=1.5,
                path_effects=[pe.withStroke(linewidth=3.5, foreground=palette.get("map_halo", palette["parchment_land"]))]))
        placed.append((x, y))
    return texts


def draw_minimap(fig, hud, story, view, mini_view, palette, gis):
    """Top-right regional minimap: real countries and lakes, red box marking the current view."""
    from matplotlib.colors import to_rgba
    from matplotlib.patches import FancyBboxPatch
    face = to_rgba(palette["hud_card_bg"], palette.get("hud_card_alpha", 1.0))
    edge = to_rgba(palette["hud_card_border"], palette.get("hud_border_alpha", 1.0))
    pw, ph = MINIMAP_PANEL[2] - MINIMAP_PANEL[0], MINIMAP_PANEL[3] - MINIMAP_PANEL[1]
    if palette.get("hud_radius"):
        hud.add_patch(FancyBboxPatch(MINIMAP_PANEL[:2], pw, ph, boxstyle=f"round,pad=0,rounding_size={palette['hud_radius']}",
                                     facecolor=face, edgecolor=edge, linewidth=palette.get("hud_border_w", 1.5)))
    else:
        hud.add_patch(Rectangle(MINIMAP_PANEL[:2], pw, ph, facecolor=face, edgecolor=edge, linewidth=palette.get("hud_border_w", 1.5)))
    mx0, my0, mw, mh = MINIMAP_MAP
    mini = fig.add_axes([mx0 / FRAME_W, my0 / FRAME_H, mw / FRAME_W, mh / FRAME_H])
    mini.set_xlim(mini_view[0], mini_view[2])
    mini.set_ylim(mini_view[1], mini_view[3])
    mini.set_xticks([])
    mini.set_yticks([])
    for s in mini.spines.values():
        s.set_edgecolor(to_rgba(palette["hud_card_border"], palette.get("hud_border_alpha", 1.0)))
        s.set_linewidth(1.0)
    mini.set_facecolor(palette.get("minimap_water", "#8CC4E8"))

    mb = box(*mini_view)
    dx, dy = mini_view[2] - mini_view[0], mini_view[3] - mini_view[1]
    cx, cy = (view[0] + view[2]) / 2.0, (view[1] + view[3]) / 2.0
    to_mpx = lambda x, y: ((x - mini_view[0]) / dx * mw, (y - mini_view[1]) / dy * mh)

    # Countries in soft tints (Natural Earth's mapcolor7 keeps neighbours different); the country
    # where the action is gets a stronger colour and a darker outline
    centre = Point(cx, cy)
    in_view = [c for c in gis["mini_countries"] if c[0].intersects(mb)]
    focus = [c for c in in_view if c[0].contains(centre)]
    for tint_id, tint in palette.get("minimap_tints", MINIMAP_TINTS).items():
        path = _poly_path([c[0] for c in in_view if c[5] == tint_id and c not in focus])
        if path is not None:
            mini.add_artist(PathPatch(path, facecolor=tint, edgecolor=palette.get("minimap_edge", "#8F7F62"), linewidth=0.6))
    path = _poly_path([c[0] for c in focus])
    if path is not None:
        mini.add_artist(PathPatch(path, facecolor=palette.get("minimap_focus", "#EDBE5A"), edgecolor=palette.get("minimap_focus_edge", "#6E5A36"), linewidth=1.1, zorder=2))
    path = _poly_path([gm for gm in gis["mini_lakes"] if gm.intersects(mb)])
    if path is not None:
        mini.add_artist(PathPatch(path, facecolor=palette.get("minimap_water", "#8CC4E8"), edgecolor="none", zorder=2.5))
    segs = _lines([gm for gm, rank in gis["mini_rivers"] if rank <= 6 and gm.intersects(mb)])
    if segs:
        mini.add_collection(LineCollection(segs, colors=palette["river_stroke"], linewidths=0.8, zorder=2.6))

    # Current view; enlarged to stay visible when the battlefield is tiny on the regional scale
    w = max(view[2] - view[0], dx * 12 / mw)
    h = max(view[3] - view[1], dy * 12 / mh)
    mini.add_patch(Rectangle((cx - w / 2, cy - h / 2), w, h, facecolor="none", edgecolor="#C83E3B", linewidth=2.0, zorder=5))

    # Capitals with names, then country names, each kept clear of the red box and of one another
    taken = [to_mpx(cx, cy)]
    clear = lambda p, r: all(math.hypot(p[0] - q[0], p[1] - q[1]) > r for q in taken)
    caps = sorted([c for c in gis["mini_cities"] if "capital" in c[3].lower() and "Admin-0" in c[3]], key=lambda c: c[2])
    for geom, name, rank, _ in caps:
        x, y = geom.x, geom.y
        p = to_mpx(x, y)
        if 12 < p[0] < mw - 40 and 10 < p[1] < mh - 12 and clear(p, 34):
            mini.plot(x, y, marker="o", markersize=3.6, color=palette["text_ink"], zorder=6)
            mini.text(x + dx * 5 / mw, y, name, fontsize=9, fontweight="bold", color=palette["text_ink"], zorder=6,
                      ha="left", va="center", path_effects=[pe.withStroke(linewidth=2.2, foreground=palette.get("minimap_halo", "#FFFFFF"), alpha=0.6)])
            taken.append(p)
    for gm, name, lx, ly, rank, _ in in_view:
        if name and lx is not None and rank <= 5:
            p = to_mpx(lx, ly)
            if 0.1 * mw < p[0] < 0.9 * mw and 0.12 * mh < p[1] < 0.9 * mh and clear(p, 30):
                mini.text(lx, ly, name.upper(), fontsize=7.5, color=palette.get("minimap_label", "#5C4B2E"), ha="center", va="center", zorder=4)
                taken.append(p)

    hud.text((MINIMAP_PANEL[0] + MINIMAP_PANEL[2]) / 2, MINIMAP_PANEL[1] + 5, story["meta"].get("region_label", "EUROPE"),
             fontsize=11 if "label_font" in palette else 12, color=palette["text_muted"], ha="center", va="bottom",
             **({"family": palette["label_font"], "fontweight": "semibold"} if "label_font" in palette else {}))


def draw_scale_and_credits(hud, view, palette, gis):
    """Bottom-left km scale bar and the data attribution line (OpenStreetMap's licence requires credit)."""
    km_per_px = span_km(view) / FRAME_W
    length = None
    for L in (0.1, 0.2, 0.25, 0.5, 1, 2, 2.5, 5, 10, 20, 25, 50, 100, 200, 250, 500, 1000, 2000):
        if 110 <= L / km_per_px <= 260:
            length = L
            break
    if length is not None:
        x0, y0, bar_px = 40, 44, length / km_per_px
        for i in range(4):
            hud.add_patch(Rectangle((x0 + i * bar_px / 4, y0), bar_px / 4, 5,
                                    facecolor=palette["text_ink"] if i % 2 == 0 else palette["hud_card_bg"],
                                    edgecolor=palette["text_ink"], linewidth=0.6))
        for i, frac in enumerate((0, 0.5, 1.0)):
            val = length * frac
            txt = f"{val:g}" + (" km" if frac == 1.0 else "")
            hud.text(x0 + bar_px * frac, y0 + 9, txt, fontsize=11.5,
                     **({"family": palette["label_font"]} if "label_font" in palette else {}),
                     color=palette.get("map_ink", palette["text_ink"]), ha="center", va="bottom",
                     path_effects=[pe.withStroke(linewidth=3, foreground=palette.get("map_halo", palette["parchment_land"]))])

    parts = []
    if "ne" in gis["sources"]:
        parts.append("Map data: Natural Earth")
    if "osm" in gis["sources"]:
        parts.append("rivers, lakes & woods © OpenStreetMap contributors (ODbL), modern survey")
    if "sat" in gis["sources"]:
        img_credit = ("satellite imagery: NASA Blue Marble, NASA/USGS Landsat WELD (modern)" if "NASA" in gis.get("sat_source", "")
                      else "aerial imagery: USGS National Map / USDA NAIP (modern)")
        if "Sentinel" in gis.get("sat_sources", ""):
            img_credit += f"; contains modified Copernicus Sentinel data {gis.get('sentinel_year', 2024)}"
        parts = [p for p in parts if not p.startswith("rivers")] + [img_credit] + (["rivers © OpenStreetMap contributors (ODbL)"] if "osm" in gis["sources"] else [])
    elif "elev" in gis["sources"]:
        parts.append("elevation: Mapzen Terrain Tiles")
    if gis.get("extra_credit"):
        parts.append(gis["extra_credit"])
    if gis.get("map_credit"):            # story meta "map_credit": the film's own credit line (Thermopylae's chart)
        parts = [gis["map_credit"]]
    if parts:
        if "sat" not in gis["sources"] and not gis.get("map_credit"):
            parts.append("roads approximate")
        hud.text(30, 6, " · ".join(parts), fontsize=10, color=palette.get("map_muted", palette["text_muted"]), va="bottom",
                 **({"family": palette["label_font"]} if "label_font" in palette else {}),
                 path_effects=[pe.withStroke(linewidth=3, foreground=palette.get("map_halo", palette["parchment_land"]))])
