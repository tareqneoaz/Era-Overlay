"""
Shared geographic helpers for the Era Overlay engine: view framing and project extents.
All bboxes are [min_lon, min_lat, max_lon, max_lat] in degrees.
"""
import math

FRAME_ASPECT = 1920 / 1080          # main map frame (width / height)
MINIMAP_ASPECT = 320 / 168          # inset minimap panel


def fit_aspect(bbox, aspect=None):
    """Expands a bbox around its centre so it fills a frame of `aspect` without
    stretching the ground: 1 km east-west equals 1 km north-south on screen."""
    aspect = FRAME_ASPECT if aspect is None else aspect   # the frame shape in use (landscape film or vertical Short)
    min_lon, min_lat, max_lon, max_lat = bbox
    cx, cy = (min_lon + max_lon) / 2.0, (min_lat + max_lat) / 2.0
    k = max(0.05, math.cos(math.radians(cy)))
    w = (max_lon - min_lon) * k
    h = max_lat - min_lat
    if w / h < aspect:
        w = h * aspect
    else:
        h = w / aspect
    half_lon, half_lat = w / k / 2.0, h / 2.0
    return [cx - half_lon, cy - half_lat, cx + half_lon, cy + half_lat]


def pad_bbox(bbox, frac):
    min_lon, min_lat, max_lon, max_lat = bbox
    px, py = (max_lon - min_lon) * frac, (max_lat - min_lat) * frac
    return [min_lon - px, min_lat - py, max_lon + px, max_lat + py]


INTRO_ZOOM = 1.8   # the film opens this much wider than the first beat and glides in


def scale_bbox(bbox, factor):
    """Scales a bbox about its centre (factor > 1 widens the view, < 1 zooms in)."""
    cx, cy = (bbox[0] + bbox[2]) / 2.0, (bbox[1] + bbox[3]) / 2.0
    hw, hh = (bbox[2] - bbox[0]) / 2.0 * factor, (bbox[3] - bbox[1]) / 2.0 * factor
    return [cx - hw, cy - hh, cx + hw, cy + hh]


def project_extent(story):
    """Union of every view the film will show (master, all beat cameras, the opening wide shot), aspect-fitted and padded."""
    boxes = [story["meta"]["master_bbox"]] + [b["camera_bbox"] for b in story.get("beats", []) if "camera_bbox" in b]
    if story.get("beats"):
        boxes.append(scale_bbox(story["beats"][0]["camera_bbox"], story["meta"].get("intro_zoom", INTRO_ZOOM)))
    boxes = [fit_aspect(b) for b in boxes]
    union = [min(b[0] for b in boxes), min(b[1] for b in boxes), max(b[2] for b in boxes), max(b[3] for b in boxes)]
    return pad_bbox(union, 0.10)


def minimap_bbox(story):
    """Regional context box for the top-right minimap: story meta `minimap_bbox`, or an automatic
    window about 8x wider than the main view (never narrower than 15 degrees of longitude, so a few
    capitals and neighbouring countries are always in sight)."""
    meta = story["meta"]
    if "minimap_bbox" in meta:
        return fit_aspect(meta["minimap_bbox"], MINIMAP_ASPECT)
    min_lon, min_lat, max_lon, max_lat = fit_aspect(meta["master_bbox"])
    cx, cy = (min_lon + max_lon) / 2.0, (min_lat + max_lat) / 2.0
    half = max(7.5, (max_lon - min_lon) * 4.0)
    return fit_aspect([cx - half, cy - 0.01, cx + half, cy + 0.01], MINIMAP_ASPECT)


def span_km(bbox):
    """East-west width of a bbox in kilometres, measured at its centre latitude."""
    cy = (bbox[1] + bbox[3]) / 2.0
    return (bbox[2] - bbox[0]) * 111.32 * math.cos(math.radians(cy))
