"""Drawn sea chart with a shoreline that changes through time (Siege of Tyre, Dec 2026; owner's choice of 13 Dec
2026: "drawn chart"). The coast is the film's main character: it is redrawn on every frame from dated shorelines,
so the sea can flood back over today's land, a causeway can grow across a strait, and a thin road can fatten into
an isthmus. The real satellite photograph appears only where the story says "today".

Story format
  meta.map_style: "chart"          this module draws the map instead of the satellite or parchment base
  meta.base_mosaic: false          the map is drawn per frame (the coast moves)
  meta.chart: {
      "states": "shore_states.npz",   in gis/: land masks on one lon/lat grid, one per dated stage, plus "bank"
      "stages": ["bc332", "bc332_road", "today"],   stage 0, 1, 2 ... (beat chart "shore" moves between them)
      "today": "chart_today.npz",     in gis/: the satellite photo ("tci") and a shallow-water proxy ("shallow")
      "lines": "shore_lines.json",    in gis/: "causeway" (mainland -> island), "island_east_332"
      "island_box": [lon0, lat0, lon1, lat1],   the ancient island (its wall line and red tint are cut to it)
      "breach": [lon, lat],           where the wall falls
      "drift": [[[lon, lat], ...], ...],   sand-drift streams, each ending at the causeway
      "haul": [[lon, lat], ...]       the stone route from the old town on the shore to the causeway's head }
  beat.chart: the state at the start of the beat (any of):
      shore 0..n-1 (float; between two stages the coast morphs through the signed distance of both),
      bank 0..1 (the sand bank seen through clear water; 0.15 a faint pale shape), photo 0..1 (the satellite
      photograph over the drawing), road 0..1 (built length, from the mainland), road_w (width factor; 1 = 60 m),
      island 0..1 (Tyre's red tint), walls 0..1 (the walls rise), breach 0..1 (the south wall falls),
      towers 0..1, burnt 0..1 (the towers char), drift 0..1 (sand flows and stops at the road), haul 0..1,
      plan 0..1 (the road's planned course, a gold dashed line drawing on), stakes 0..1 (rows of stakes pegged
      out along the course, ahead of the built road), streets 0..1 (today's streets from gis/streets.json,
      OpenStreetMap, drawing themselves outward from the middle of the old causeway)
  wide views (regional coast, Issus, Cyprus, the Aegean) draw the Natural Earth land in gis/natural_earth.geojson;
      wider than WIDE_DEG the detailed Tyre grid and photo are left out (from FADE_DEG they fade out)
  beat cue {"type": "chart", "at": word, "to": {field: value, ...}, "dur": seconds}: on the spoken word the fields
      ease to their new values (the coast floods back on "island", the road grows on "creep", the bank appears
      on "sand"). The build carries each beat's end state into the next beat's `chart`.
  Photo-base mode (Thermopylae, Dec 2026): meta.chart "photo_base": true keeps the satellite photo as the ground
      everywhere (the mountain stays real) and paints the sea of the moment over it as a teal wash whose edge is a
      soft band "band_m" metres wide (default 400: the reconstruction's uncertainty), so an old coast is never a
      crisp line; beat field wash 0..1 is the wash's strength (0: today's photo alone). "wide_deg" / "fade_deg"
      band_near {at, radius_m, band_m} narrows the band where the shore is known closely (Thermopylae: cores
      drilled across the pass). "wide_deg" / "fade_deg" override WIDE_DEG / FADE_DEG for a bigger grid (a whole gulf instead of one island).
Everything reconstructed (the 332 BC coast, the bank, the causeway line, wall heights) is approximate and said to
be so in meta.loss_note; the today coast is measured from Copernicus Sentinel-2.
"""
import json
import math
import os

import numpy as np
from matplotlib.colors import to_rgb, to_rgba
from matplotlib.patches import Polygon
import matplotlib.patheffects as pe

DEEP = np.array(to_rgb("#0B1F33"))
MID = np.array(to_rgb("#143A55"))
SHALLOW = np.array(to_rgb("#2A7488"))
SAND_UNDER = np.array(to_rgb("#9CC3B4"))
WASH_DEEP = np.array(to_rgb("#1F5670"))       # photo-base mode: the old sea over the photograph
WASH_SHALLOW = np.array(to_rgb("#3F98A8"))      # sand seen through clear shallow water
LAND = "#BCA57A"
LAND_EDGE = "#F3E7C6"
TYRE_RED = "#C83E3B"
GOLD = "#E8B94A"
GOLD_DARK = "#8A6A1E"
FIELDS = ("shore", "bank", "photo", "road", "road_w", "island", "walls", "breach", "towers", "burnt", "drift", "haul",
          "plan", "stakes", "streets", "wash")
DEFAULT = dict(shore=0.0, bank=0.0, photo=0.0, road=0.0, road_w=1.0, island=0.0, walls=0.0, breach=0.0,
               towers=0.0, burnt=0.0, drift=0.0, haul=0.0, plan=0.0, stakes=0.0, streets=0.0, wash=0.0)
WIDE_DEG = 0.30          # views wider than this (degrees of longitude) show the regional land only
FADE_DEG = 0.12          # from this width the detailed grid and the photo start to fade into the regional map

_CACHE = {}


def _smooth(x):
    x = min(1.0, max(0.0, x))
    return x * x * (3 - 2 * x)


# ------------------------------------------------------------------ state
def state(beat):
    """The chart fields at this frame: the beat's starting state eased toward each `chart` cue that has begun."""
    s = dict(DEFAULT)
    s.update(beat.get("chart") or {})
    for c in sorted((c for c in beat.get("cues", []) if c.get("type") == "chart"), key=lambda c: c.get("_at", 0)):
        t = float(c.get("t", 1e9))
        if t < 0:
            continue
        u = _smooth(t / max(0.05, float(c.get("dur", 2.0))))
        for k, v in c.get("to", {}).items():
            s[k] = s[k] + (float(v) - s[k]) * u
    return s


def end_state(beat):
    """The state once every cue of the beat has run (the next beat starts from it)."""
    s = dict(DEFAULT)
    s.update(beat.get("chart") or {})
    for c in sorted((c for c in beat.get("cues", []) if c.get("type") == "chart"), key=lambda c: c.get("_at", 0)):
        s.update({k: float(v) for k, v in c.get("to", {}).items()})
    return s


# ------------------------------------------------------------------ data
def _load(story, gis_dir):
    key = gis_dir
    if key in _CACHE:
        return _CACHE[key]
    from scipy.ndimage import distance_transform_edt, gaussian_filter
    cfg = story["meta"].get("chart", {})
    st = np.load(os.path.join(gis_dir, cfg.get("states", "shore_states.npz")))
    lon0, lat0, lon1, lat1 = [float(v) for v in st["bbox"]]
    stages = cfg.get("stages", ["bc332", "bc332_road", "today"])
    sdf = []
    for name in stages:
        m = st[name].astype(bool).copy()
        e = 3                                          # the masks' outermost cells are unreliable (a land rim from
        m[:e], m[-e:] = m[e], m[-e - 1]                # the water-mask clean-up): continue the next row/column
        m[:, :e], m[:, -e:] = m[:, e:e + 1], m[:, -e - 1:-e]
        f = distance_transform_edt(~m) - distance_transform_edt(m) + 0.5   # < 0 on land (cells)
        sdf.append(gaussian_filter(f, 1.6).astype(np.float32))            # rounded, not stair-stepped, coasts
    today = np.load(os.path.join(gis_dir, cfg.get("today", "chart_today.npz")))
    with open(os.path.join(gis_dir, cfg.get("lines", "shore_lines.json")), encoding="utf-8") as f:
        lines = json.load(f)
    # The grid is padded outward with its edge values (the coast runs on straight, the sea stays sea), so a view
    # wider than the grid shows no box edge; the photo keeps its own extent (feathered edges)
    P = int(cfg.get("pad_cells", 400))
    res = float(st["res"]) if "res" in st else (lon1 - lon0) / (sdf[0].shape[1] - 1)
    pad = lambda a, mode="edge": np.pad(a, P, mode=mode)
    photo_bbox = (lon0, lat0, lon1, lat1)
    strait = gaussian_filter((sdf[-1] < 0).astype(np.float32), 7.0)
    sdf = [pad(f) for f in sdf]
    lon0, lat0, lon1, lat1 = lon0 - P * res, lat0 - P * res, lon1 + P * res, lat1 + P * res
    h, w = sdf[0].shape
    d = dict(bbox=(lon0, lat0, lon1, lat1), photo_bbox=photo_bbox, sdf=sdf, gis_dir=gis_dir,
             bank=pad(gaussian_filter(st["bank"].astype(np.float32), 9.0), "constant"),
             tci=today["tci"], shallow=pad(_rim(today["shallow"].astype(np.float32))) * _falloff(sdf[0].shape, P),
             lines=lines, cfg=cfg,
             strait=pad(strait), lon=np.linspace(lon0, lon1, w), lat=np.linspace(lat1, lat0, h))
    _CACHE.clear()
    _CACHE[key] = d
    return d


def _rim(a, e=3):
    """The measured rasters' outermost rows and columns are unreliable (zero after the water-mask clean-up):
    continue the next row/column, so the edge padding carries on the real values (no hard band end)."""
    a = a.copy()
    a[:e], a[-e:] = a[e], a[-e - 1]
    a[:, :e], a[:, -e:] = a[:, e:e + 1], a[:, -e - 1:-e]
    return a


def _falloff(shape, P, cells=120.0):
    """1 inside the measured grid, easing to 0 over `cells` beyond it: edge-padded rows (the shallow-water tint)
    would otherwise run on as straight bands with a hard corner where they meet."""
    h, w = shape
    dy = np.maximum(0, np.maximum(P - np.arange(h), np.arange(h) - (h - 1 - P)))
    dx = np.maximum(0, np.maximum(P - np.arange(w), np.arange(w) - (w - 1 - P)))
    d = np.hypot(dy[:, None], dx[None, :])
    return np.clip(1.0 - d / cells, 0, 1).astype(np.float32)


def _field(d, shore):
    n = len(d["sdf"])
    shore = min(n - 1.0, max(0.0, shore))
    i = min(n - 2, int(math.floor(shore)))
    u = shore - i
    return d["sdf"][i] * (1 - u) + d["sdf"][i + 1] * u


def _crop(d, view, pad=0.2):
    """Index window of the grid covering the view (plus a margin) and a stride keeping it near screen size."""
    lon0, lat0, lon1, lat1 = d["bbox"]
    x0, y0, x1, y1 = view
    px, py = (x1 - x0) * pad, (y1 - y0) * pad
    lon, lat = d["lon"], d["lat"]
    c0 = max(0, int(np.searchsorted(lon, x0 - px)) - 1)
    c1 = min(len(lon), int(np.searchsorted(lon, x1 + px)) + 1)
    r0 = max(0, int(np.searchsorted(-lat, -(y1 + py))) - 1)
    r1 = min(len(lat), int(np.searchsorted(-lat, -(y0 - py))) + 1)
    stride = max(1, int((c1 - c0) / 900))
    return slice(r0, r1, stride), slice(c0, c1, stride)


# ------------------------------------------------------------------ drawing
def draw_chart(ax, view, beat, story, gis_dir, palette, gis=None):
    """The whole map layer: regional land, the sea's depth tint, the sand bank, the land of this moment, the
    satellite photo, the causeway, Tyre's red island and walls, towers, sand drift and the haul of stones."""
    d = _load(story, gis_dir)
    s = state(beat)
    since = float(beat.get("_since", 1e9) or 0.0)
    since = 30.0 if since >= 1e8 else since
    x0, y0, x1, y1 = view
    ax.set_facecolor(tuple(DEEP))
    ax.add_patch(Polygon([(x0 - 1, y0 - 1), (x1 + 1, y0 - 1), (x1 + 1, y1 + 1), (x0 - 1, y1 + 1)],
                         facecolor=tuple(DEEP), edgecolor="none", zorder=0.0))
    # Regional land (Natural Earth) outside the detailed grid: wide views of the coast, Cyprus, Issus
    if gis and gis.get("ne_land"):
        from shapely.geometry import box
        vb = box(x0 - 0.5, y0 - 0.5, x1 + 0.5, y1 + 0.5)
        for g in gis["ne_land"]:
            gg = g.intersection(vb)
            for p in getattr(gg, "geoms", [gg]):
                if p.is_empty or p.geom_type != "Polygon":
                    continue
                ax.add_patch(Polygon(np.asarray(p.exterior.coords), facecolor=LAND, edgecolor=LAND_EDGE,
                                     linewidth=0.8, zorder=0.3))
    lon0, lat0, lon1, lat1 = d["bbox"]
    if x1 < lon0 or x0 > lon1 or y1 < lat0 or y0 > lat1:
        return
    vw = x1 - x0
    wide_deg = float(d["cfg"].get("wide_deg", WIDE_DEG))
    fade_deg = float(d["cfg"].get("fade_deg", FADE_DEG))
    if vw > wide_deg:                  # a regional view: Tyre is a few pixels, the Natural Earth coast carries it
        return
    grid_a = 1.0 - _smooth((vw - fade_deg) / (wide_deg - fade_deg))
    if d["cfg"].get("photo_base"):
        _draw_photo_base(ax, d, s, view, grid_a, since)
        return
    rs, cs = _crop(d, view)
    lon, lat = d["lon"][cs], d["lat"][rs]
    ext = [lon[0], lon[-1], lat[-1], lat[0]]
    f = _field(d, s["shore"])[rs, cs]
    water = np.clip(f / 3.0, 0, 1)                                     # 0 on the coast, 1 three cells out
    # Sea: deep blue far out, teal over today's shallows and over the strait of the time
    sh = d["shallow"][rs, cs]
    sh = np.maximum(sh, 0.5 * d["strait"][rs, cs])                     # the old strait: a few metres deep
    near = np.exp(-np.clip(f, 0, None) / 18.0)                          # lighter water close to any shore
    tone = np.clip(0.75 * sh + 0.35 * near, 0, 1)[..., None]
    rgb = DEEP * (1 - tone) + np.where(tone > 0.5, SHALLOW, MID) * tone
    bank = d["bank"][rs, cs] * float(s["bank"])
    rgb = rgb * (1 - bank[..., None] * 0.6) + SAND_UNDER * bank[..., None] * 0.6
    # a slow swell: broad light bands drifting shoreward (low frequency, so it never reads as hatching)
    swell = 0.005 * np.sin((lon[None, :] - lon[0]) * 700 + (lat[:, None] - lat[-1]) * 500 - since * 0.6)
    rgb = np.clip(rgb + swell[..., None] * water[..., None], 0, 1)
    if grid_a < 0.999:                 # zooming out: the grid's square fades into the regional map
        h_, w_ = rgb.shape[:2]
        ry = np.minimum(np.arange(h_), np.arange(h_)[::-1]) / max(1.0, 0.18 * h_)
        rx = np.minimum(np.arange(w_), np.arange(w_)[::-1]) / max(1.0, 0.18 * w_)
        edge = np.clip(np.minimum(ry[:, None], rx[None, :]), 0, 1)
        rgb = np.dstack([rgb, edge * grid_a])
    ax.imshow(rgb, extent=ext, origin="upper", interpolation="bilinear", zorder=0.4, aspect="auto")
    # Land of this moment: smooth vector edges from the signed distance
    gx, gy = np.meshgrid(lon, lat)
    ax.contourf(gx, gy, f, levels=[-1e9, 0.0], colors=[LAND], zorder=0.6, antialiased=True, alpha=grid_a)
    cs_ = ax.contour(gx, gy, f, levels=[0.0], colors=[LAND_EDGE], linewidths=1.4, zorder=0.65, alpha=grid_a)
    cs_.set_path_effects([pe.withStroke(linewidth=4.5, foreground=to_rgba("#06121D", 0.45))])
    # The satellite photograph (only in the "today" moments)
    if s["photo"] > 0.01:
        lo0, la0, lo1, la1 = d["photo_bbox"]
        if "tci_rgba" not in d:                  # the photo's edges feathered, so no hard frame shows on wide views
            h, w = d["tci"].shape[:2]
            ry = np.minimum(np.arange(h), np.arange(h)[::-1]) / 90.0
            rx = np.minimum(np.arange(w), np.arange(w)[::-1]) / 90.0
            a = np.clip(np.minimum(ry[:, None], rx[None, :]), 0, 1)
            d["tci_rgba"] = np.dstack([d["tci"].astype(np.float32) / 255.0, a]).astype(np.float32)
        ax.imshow(d["tci_rgba"], extent=[lo0, lo1, la0, la1], origin="upper", interpolation="bilinear",
                  alpha=float(min(1.0, s["photo"])) * grid_a, zorder=0.7, aspect="auto")
    _draw_streets(ax, d, s, grid_a)
    _draw_island(ax, d, s, gx, gy, rs, cs)
    _draw_haul(ax, d, s, since)
    _draw_plan(ax, d, s)
    _draw_road(ax, d, s)
    _draw_drift(ax, d, s, since)
    _draw_towers(ax, d, s)


def _photo_rgba(d):
    if "tci_rgba" not in d:                      # the photo's edges feathered, so no hard frame shows on wide views
        h, w = d["tci"].shape[:2]
        ry = np.minimum(np.arange(h), np.arange(h)[::-1]) / 90.0
        rx = np.minimum(np.arange(w), np.arange(w)[::-1]) / 90.0
        a = np.clip(np.minimum(ry[:, None], rx[None, :]), 0, 1)
        d["tci_rgba"] = np.dstack([d["tci"].astype(np.float32) / 255.0, a]).astype(np.float32)
    return d["tci_rgba"]


def _draw_photo_base(ax, d, s, view, grid_a, since):
    """Photo-base mode: the real photo is the ground; the sea of the moment (shore field) is a teal wash over it
    with a soft edge band (the reconstruction's uncertainty), strength s["wash"]."""
    lo0, la0, lo1, la1 = d["photo_bbox"]
    ax.imshow(_photo_rgba(d), extent=[lo0, lo1, la0, la1], origin="upper", interpolation="bilinear",
              alpha=grid_a, zorder=0.5, aspect="auto")
    wash = float(min(1.0, s["wash"]))
    if wash <= 0.01:
        return
    rs, cs = _crop(d, view)
    lon, lat = d["lon"][cs], d["lat"][rs]
    ext = [lon[0], lon[-1], lat[-1], lat[0]]
    f = _field(d, s["shore"])[rs, cs]                                   # cells, > 0 at sea
    res_m = float(d["cfg"].get("res_m", 0.0)) or (d["lon"][1] - d["lon"][0]) * 111320.0 * 0.78
    band = float(d["cfg"].get("band_m", 400.0)) / res_m                 # the edge band in cells
    near_cfg = d["cfg"].get("band_near")             # where the shore is known closely (cores across the pass)
    if near_cfg:
        dx = (lon[None, :] - near_cfg["at"][0]) * 111320.0 * 0.78
        dy = (lat[:, None] - near_cfg["at"][1]) * 111320.0
        k = np.clip(np.hypot(dx, dy) / float(near_cfg.get("radius_m", 2500.0)), 0, 1)
        k = k * k * (3 - 2 * k)
        band = (float(near_cfg.get("band_m", 80.0)) / res_m) * (1 - k) + band * k
    a = np.clip((f + band * 0.5) / band, 0, 1)
    a = a * a * (3 - 2 * a)                                              # soft band centred on the line
    sh = d["shallow"][rs, cs]
    near = np.exp(-np.clip(f, 0, None) / (2.5 * band))                  # lighter, more turquoise near the shore
    tone = np.clip(0.55 * sh + 0.6 * near, 0, 1)[..., None]
    rgb = WASH_DEEP * (1 - tone) + WASH_SHALLOW * tone                # a living gulf's teal, not the chart's navy
    swell = 0.012 * np.sin((lon[None, :] - lon[0]) * 900 + (lat[:, None] - lat[-1]) * 650 - since * 0.6)
    rgb = np.clip(rgb + (swell * a)[..., None], 0, 1)
    alpha = ((0.82 + 0.15 * a) * a * wash * grid_a).astype(np.float32)   # opaque out at sea: no ghost fields
    ax.imshow(np.dstack([rgb, alpha]), extent=ext, origin="upper", interpolation="bilinear", zorder=0.75,
              aspect="auto")


def _metres(ax, m):
    """Pixels per metre at the view's latitude (lon/lat axes)."""
    x0, x1 = ax.get_xlim()
    y0, y1 = ax.get_ylim()
    px_per_deg_lat = ax.bbox.height / (y1 - y0)
    return m / 111320.0 * px_per_deg_lat


def _causeway(d):
    return np.asarray(d["lines"]["causeway"], float)


def _cut(route, frac):
    seg = np.hypot(*np.diff(route, axis=0).T)
    total = seg.sum()
    if frac <= 0 or total <= 0:
        return route[:1]
    want, out = total * min(1.0, frac), [route[0]]
    for a, b, l in zip(route[:-1], route[1:], seg):
        if want <= l:
            out.append(a + (b - a) * (want / l))
            break
        out.append(b)
        want -= l
    return np.asarray(out)


def _strip(ax, line, width_px):
    """A polygon `width_px` wide along a lon/lat polyline (in screen space, back to data)."""
    p = ax.transData.transform(line)
    if len(p) < 2 or np.hypot(*(p[-1] - p[0])) < 0.5:
        return None
    left, right = [], []
    for k in range(len(p)):
        a = p[max(0, k - 1)]
        b = p[min(len(p) - 1, k + 1)]
        t = b - a
        t = t / (np.hypot(*t) + 1e-9)
        nrm = np.array([-t[1], t[0]]) * width_px / 2
        left.append(p[k] + nrm)
        right.append(p[k] - nrm)
    poly = np.vstack([left, right[::-1]])
    return ax.transData.inverted().transform(poly)


def _draw_road(ax, d, s):
    if s["road"] <= 0.005:
        return
    line = _cut(_causeway(d), s["road"])
    w = max(3.0, _metres(ax, 60.0 * s["road_w"]))
    poly = _strip(ax, line, w)
    if poly is None:
        return
    ax.add_patch(Polygon(poly, facecolor=GOLD, edgecolor=GOLD_DARK, linewidth=1.2, zorder=1.5,
                         path_effects=[pe.withStroke(linewidth=6, foreground=to_rgba(GOLD, 0.25))]))
    # block courses across the road, so it reads as built of stone
    p = ax.transData.transform(line)
    seg = np.hypot(*np.diff(p, axis=0).T)
    step = max(10.0, w * 0.9)
    inv = ax.transData.inverted()
    dist = 0.0
    for a, b, l in zip(p[:-1], p[1:], seg):
        t = (b - a) / (l + 1e-9)
        nrm = np.array([-t[1], t[0]]) * w * 0.42
        k = step - (dist % step)
        while k < l:
            q = a + t * k
            ax.plot(*inv.transform(np.array([q + nrm, q - nrm])).T, color=GOLD_DARK, linewidth=0.8, alpha=0.6,
                    zorder=1.55)
            k += step
        dist += l
    if s["road"] < 0.999:                       # the working head: a pale splash where stone goes in
        tip = p[-1]
        ax.plot(*inv.transform(tip), marker="o", markersize=w * 0.9, markerfacecolor="none",
                markeredgecolor="#FFFFFF", markeredgewidth=1.2, alpha=0.55, zorder=1.6)


def _draw_streets(ax, d, s, grid_a=1.0):
    """Today's streets (OpenStreetMap, © OpenStreetMap contributors, ODbL) spreading out from the old causeway."""
    if s["streets"] <= 0.01:
        return
    if "streets" not in d:
        path = os.path.join(d.get("gis_dir", ""), "streets.json")
        d["streets"] = json.load(open(path, encoding="utf-8")) if os.path.exists(path) else {"lines": [], "major": []}
    st = d["streets"]
    if not st["lines"]:
        return
    from matplotlib.collections import LineCollection
    c0 = np.mean(_causeway(d), axis=0)
    reach = 0.025 * _smooth(s["streets"])                  # degrees from the causeway's middle
    keep, widths = [], []
    for line, big in zip(st["lines"], st["major"]):
        a = np.asarray(line)
        if np.hypot(*(a.mean(axis=0) - c0)) <= reach:
            keep.append(a)
            widths.append(2.0 if big else 1.0)
    if keep:
        a = min(1.0, s["streets"]) * 0.8 * grid_a
        ax.add_collection(LineCollection(keep, colors=[to_rgba("#F6EFD9", a)], linewidths=widths, zorder=0.75,
                                         capstyle="round"))


def _draw_plan(ax, d, s):
    """The road's planned course (a gold dashed line drawing on, mainland to island) and the rows of stakes pegged
    out ahead of the built road (Arrian 2.18.3: stakes driven into the mud, stones laid between them)."""
    route = _causeway(d)
    if s["plan"] > 0.01:
        line = _cut(route, s["plan"])
        if len(line) > 1:
            ax.plot(line[:, 0], line[:, 1], color=GOLD, linewidth=3.2, linestyle=(0, (4, 3)), alpha=0.9,
                    solid_capstyle="round", zorder=1.45,
                    path_effects=[pe.withStroke(linewidth=7, foreground=to_rgba("#06121D", 0.45))])
    if s["stakes"] > 0.01:
        a, b = max(0.0, s["road"] - 0.02), s["stakes"]
        if b <= a:
            return
        p = ax.transData.transform(route)
        seg = np.hypot(*np.diff(p, axis=0).T)
        total = seg.sum()
        w = max(3.0, _metres(ax, 60.0 * s["road_w"]))
        step = max(9.0, w * 0.55)
        inv = ax.transData.inverted()
        pts = []
        dist = 0.0
        for q0, q1, l in zip(p[:-1], p[1:], seg):
            t = (q1 - q0) / (l + 1e-9)
            nrm = np.array([-t[1], t[0]]) * w * 0.5
            k = step - (dist % step)
            while k < l:
                f = (dist + k) / total
                if a <= f <= b:
                    q = q0 + t * k
                    pts += [q + nrm, q - nrm]
                k += step
            dist += l
        if pts:
            xy = inv.transform(np.array(pts))
            ax.scatter(xy[:, 0], xy[:, 1], s=max(10.0, w * 0.22) ** 2 * 0.25, c="#5A3A1E", edgecolors="#F3E7C6",
                       linewidths=0.9, zorder=1.47, marker="s")


def _island_mask_sdf(d, gx, gy, rs, cs):
    box = d["cfg"].get("island_box")
    f0 = d["sdf"][0][rs, cs]
    if not box:
        return f0
    inside = (gx >= box[0]) & (gx <= box[2]) & (gy >= box[1]) & (gy <= box[3])
    return np.where(inside, f0, np.abs(f0) + 5)


def _draw_island(ax, d, s, gx, gy, rs, cs):
    if s["island"] <= 0.01 and s["walls"] <= 0.01:
        return
    fi = _island_mask_sdf(d, gx, gy, rs, cs)
    if s["island"] > 0.01:
        ax.contourf(gx, gy, fi, levels=[-1e9, 0.0], colors=[TYRE_RED], alpha=0.55 * min(1, s["island"]), zorder=0.8)
    if s["walls"] > 0.01:
        h = s["walls"]
        lw = 2.0 + 3.0 * h
        cs_ = ax.contour(gx, gy, fi, levels=[0.0], colors=[to_rgba("#7E1F1C", min(1, h))], linewidths=lw, zorder=1.7)
        segs = [p.vertices for p in cs_.get_paths() if len(p.vertices) > 2]
        cs_.remove()
        breach = d["cfg"].get("breach")
        rad = _metres(ax, 120.0) * s["breach"]
        for v in segs:
            px = ax.transData.transform(v)
            if breach is not None and rad > 1:
                bp = ax.transData.transform(breach)
                gap = np.hypot(*(px - bp).T) < rad
            else:
                gap = np.zeros(len(px), bool)
            # the wall in two tones: a dark base and a lit top lifted by its height (a raised rampart)
            lift = np.array([0.0, 5.0 * h])
            for k0, k1 in _runs(~gap):
                base = v[k0:k1 + 1]
                ax.plot(*base.T, color="#5C1715", linewidth=lw + 1.5, alpha=min(1, h), zorder=1.7,
                        solid_capstyle="round")
                top = ax.transData.inverted().transform(ax.transData.transform(base) + lift)
                ax.plot(*top.T, color=TYRE_RED, linewidth=lw, alpha=min(1, h), zorder=1.72, solid_capstyle="round",
                        path_effects=[pe.withStroke(linewidth=lw + 3, foreground=to_rgba("#000000", 0.3 * h))])
            if gap.any():                         # rubble where the wall came down
                rng = np.random.default_rng(7)
                pts = px[gap]
                for q in pts[:: max(1, len(pts) // 40)]:
                    j = rng.normal(0, 4, 2)
                    ax.plot(*ax.transData.inverted().transform(q + j), marker="s", markersize=3 + rng.random() * 3,
                            color="#9C8F7A", markeredgecolor="#3A2F25", markeredgewidth=0.5, zorder=1.73,
                            alpha=min(1, s["breach"] * 1.5))


def _runs(mask):
    out, start = [], None
    for k, m in enumerate(mask):
        if m and start is None:
            start = k
        if not m and start is not None:
            if k - 1 > start:
                out.append((start, k - 1))
            start = None
    if start is not None and len(mask) - 1 > start:
        out.append((start, len(mask) - 1))
    return out


def _flow(ax, route, n, since, speed_px, color, size, alpha, z, stop_frac=1.0, seed=0, spread=7):
    p = ax.transData.transform(np.asarray(route, float))
    seg = np.hypot(*np.diff(p, axis=0).T)
    total = seg.sum()
    if total < 5:
        return
    rng = np.random.default_rng(seed)
    off = rng.random(n)
    lat_off = rng.normal(0, spread, n)
    inv = ax.transData.inverted()
    for k in range(n):
        u = (off[k] + since * speed_px / total) % 1.0
        u = min(u, stop_frac)
        want = u * total
        for a, b, l in zip(p[:-1], p[1:], seg):
            if want <= l:
                q = a + (b - a) * (want / (l + 1e-9))
                t = (b - a) / (l + 1e-9)
                q = q + np.array([-t[1], t[0]]) * lat_off[k]
                break
            want -= l
        fade = min(1.0, u / 0.08) * (1.0 - max(0.0, (u - 0.85) / 0.15)) if stop_frac >= 1 else min(1.0, u / 0.08)
        ax.plot(*inv.transform(q), marker="o", markersize=size, color=color, markeredgecolor="none",
                alpha=alpha * fade, zorder=z)


def _draw_drift(ax, d, s, since):
    if s["drift"] <= 0.01:
        return
    for k, route in enumerate(d["cfg"].get("drift", [])):
        _flow(ax, route, 90, since, 42.0, "#F6E6B4", 5.0, 0.9 * s["drift"], 1.8, seed=11 + k, spread=22)


def _draw_haul(ax, d, s, since):
    if s["haul"] <= 0.01 or not d["cfg"].get("haul"):
        return
    route = list(d["cfg"]["haul"]) + [list(_cut(_causeway(d), max(0.02, s["road"]))[-1])]
    _flow(ax, route, 26, since, 55.0, "#D9D2C3", 4.2, 0.95 * s["haul"], 1.9, seed=5)


def _draw_towers(ax, d, s):
    if s["towers"] <= 0.01:
        return
    tip = _cut(_causeway(d), max(0.05, s["road"]))
    p = ax.transData.transform(tip)
    head = p[-1]
    t = p[-1] - p[-2] if len(p) > 1 else np.array([1.0, 0.0])
    t = t / (np.hypot(*t) + 1e-9)
    nrm = np.array([-t[1], t[0]])
    w = max(3.0, _metres(ax, 60.0 * s["road_w"]))
    size = max(30.0, w * 1.1) * s["towers"]
    inv = ax.transData.inverted()
    burnt = s["burnt"]
    face = tuple(np.array(to_rgb("#8B5A2B")) * (1 - burnt) + np.array(to_rgb("#2A211B")) * burnt)
    for sgn in (1, -1):
        c = head - t * size * 0.75 + nrm * sgn * size * 0.62
        sq = np.array([[-1, -1], [1, -1], [1, 1], [-1, 1]]) * size / 2
        rot = np.array([[t[0], -t[1]], [t[1], t[0]]])
        pts = sq @ rot.T + c
        ax.add_patch(Polygon(inv.transform(pts), facecolor=face, edgecolor="#F5F3EE", linewidth=1.4, zorder=2.0))
        # hides on the front face: a lighter band
        hide = np.array([[0.55, -1], [1, -1], [1, 1], [0.55, 1]]) * size / 2
        ax.add_patch(Polygon(inv.transform(hide @ rot.T + c), facecolor="#C9A27A" if burnt < 0.5 else "#3A2E26",
                             edgecolor="none", alpha=0.9, zorder=2.01))


# ------------------------------------------------------------------ fire-ship diagram card (screen space)
def _draw_core(hud, c, FW, FH, a, t, fonts=("DejaVu Sans",)):
    """Cue {"type": "diagram", "kind": "core", "at": word, "title", "layers": [{"name", "color", "h"}], "note",
    "side", "sink_sec", "highlight": layer index, "mark": text}: a drill core sinking through the ground on a dark
    glass card (Thermopylae, Dec 2026). The column is drawn layer on layer; a drill rod goes down through it, each
    layer lights and is named as the rod reaches it. With `highlight` the card pops up with every layer already
    shown and only that layer lit, its `mark` beside it (one core's one finding). Not to scale: say so in `note`."""
    from matplotlib.patches import FancyBboxPatch, Rectangle
    S = FH / 1080.0
    vertical = FH > FW
    if vertical:
        S = min(S, FW * 0.94 / 600)
    w, h = 600 * S, 640 * S
    x0 = (FW - w - 70 * S) if c.get("side", "right") == "right" else 70 * S
    if vertical:
        x0 = (FW - w) / 2
    y0 = (FH - h) / 2 + 20 * S
    k = _smooth(t / 0.4)
    if k <= 0.01:
        return
    A = a * k
    hud.add_patch(FancyBboxPatch((x0, y0), w, h, boxstyle=f"round,pad=0,rounding_size={12 * S}",
                                 facecolor=to_rgba("#0E151D", 0.88 * A), edgecolor=to_rgba("#F5F3EE", 0.35 * A),
                                 linewidth=1.0, zorder=11))
    fam = list(fonts)
    hud.text(x0 + w / 2, y0 + h - 34 * S, c.get("title", ""), fontsize=30 * S / 1.39, color=to_rgba("#F5F3EE", A),
             ha="center", va="center", fontweight="bold", family=fam, zorder=11.5)
    layers = c.get("layers", [])
    tot = sum(float(L.get("h", 1.0)) for L in layers) or 1.0
    cx0, cw = x0 + 44 * S, 150 * S
    top, bot = y0 + h - 84 * S, y0 + 70 * S
    hl = c.get("highlight")
    sink = float(c.get("sink_sec", 1.1))
    rod = min(1.0, max(0.0, (t - 0.6) / (sink * max(1, len(layers))))) if hl is None else 1.0
    y = top
    for i, L in enumerate(layers):
        lh = (top - bot) * float(L.get("h", 1.0)) / tot
        reach = (top - y) / (top - bot)
        lit = _smooth((rod - reach) * (top - bot) / max(lh, 1e-6) * 1.5) if hl is None else (1.0 if i == hl else 0.0)
        shown = 1.0 if hl is not None else (0.35 + 0.65 * lit)
        hud.add_patch(Rectangle((cx0, y - lh), cw, lh, facecolor=to_rgba(L.get("color", "#8C7A5B"), A * shown),
                                edgecolor=to_rgba("#0A0F18", A), linewidth=1.0, zorder=11.2))
        if hl is not None and i != hl:
            hud.add_patch(Rectangle((cx0, y - lh), cw, lh, facecolor=to_rgba("#0E151D", A * 0.55), edgecolor="none",
                                    zorder=11.25))
        name_a = A * (lit if hl is None else (1.0 if i == hl else 0.55))
        if name_a > 0.01:
            hud.text(cx0 + cw + 26 * S, y - lh / 2, L["name"], fontsize=(30 if i == hl else 26) * S / 1.39,
                     color=to_rgba("#FFFFFF" if (hl is None or i == hl) else "#C9CDD2", name_a), ha="left",
                     va="center", fontweight="bold" if i == hl else "normal", family=fam, zorder=11.5)
        if hl is not None and i == hl and c.get("mark"):
            m = _smooth((t - 0.5) / 0.5)
            hud.add_patch(Rectangle((cx0 - 6 * S, y - lh - 3 * S), cw + 12 * S, lh + 6 * S, fill=False,
                                    edgecolor=to_rgba("#F2C14E", A * m), linewidth=3.0, zorder=11.6))
            hud.text(cx0 + cw + 26 * S, y - lh / 2 - 38 * S, c["mark"], fontsize=24 * S / 1.39,
                     color=to_rgba("#F2C14E", A * m), ha="left", va="center", fontweight="bold", family=fam,
                     zorder=11.5)
        y -= lh
    if hl is None:                                  # the drill rod going down the column's middle
        ry = top + 26 * S - (top - bot + 26 * S) * rod
        hud.add_patch(Rectangle((cx0 + cw / 2 - 7 * S, ry), 14 * S, top + 30 * S - ry,
                                facecolor=to_rgba("#E8E4DA", A), edgecolor=to_rgba("#0A0F18", A), linewidth=1.2,
                                zorder=11.4))
    if c.get("note"):
        hud.text(x0 + w / 2, y0 + 30 * S, c["note"], fontsize=20 * S / 1.39, color=to_rgba("#AEB4BB", A),
                 ha="center", va="center", style="italic", family=fam, zorder=11.5)


def _draw_pass_section(hud, c, FW, FH, a, t, fonts=("DejaVu Sans",)):
    """Cue {"type": "diagram", "kind": "pass_section", "at": word, "steps": {"bracket": word, "shore": word},
    "width_label", "labels": {"mountain", "strip", "marsh", "sea", "wall"}, "note"}: a cut across a coastal pass
    (Thermopylae, Dec 2026), mountain on the left, sea on the right: the steep mountain, the flat strip with the
    road and the wall, a gentle slope into a marshy shore and shallow water. On "bracket" a bracket spans the strip
    with its width; on "shore" reeds rise along the marsh and a small boat rests at the water's edge. Never to
    scale (say so in `note`)."""
    from matplotlib.patches import FancyBboxPatch, Rectangle
    S = FH / 1080.0
    vertical = FH > FW
    w, h = (min(1500 * S, FW * 0.96), 640 * S)
    x0, y0 = (FW - w) / 2, (FH - h) / 2 + 30 * S
    k = _smooth(t / 0.45)
    if k <= 0.01:
        return
    A = a * k
    fam = list(fonts)
    steps = c.get("_steps") or {}

    def step(key, lag=0.0):
        return _smooth((t - float(steps.get(key, 1e9)) - lag) / 0.6)
    hud.add_patch(FancyBboxPatch((x0, y0), w, h, boxstyle=f"round,pad=0,rounding_size={12 * S}",
                                 facecolor=to_rgba("#0E151D", 0.9 * A), edgecolor=to_rgba("#F5F3EE", 0.35 * A),
                                 linewidth=1.0, zorder=11))
    L = c.get("labels", {})
    gx = lambda f: x0 + w * f                                  # noqa: E731
    gy = lambda f: y0 + h * f                                  # noqa: E731
    base, road_y, sea_y = 0.20, 0.42, 0.36
    # the mountain: a steep slope on the left
    mt = [(gx(0.03), gy(base)), (gx(0.03), gy(0.90)), (gx(0.10), gy(0.86)), (gx(0.17), gy(0.70)),
          (gx(0.22), gy(0.52)), (gx(0.25), gy(road_y)), (gx(0.25), gy(base))]
    hud.add_patch(Polygon(mt, facecolor=to_rgba("#4E5A3C", A), edgecolor=to_rgba("#0A0F18", A), linewidth=1.2,
                          zorder=11.2))
    # the strip: flat ground, then a gentle slope down into the marsh and the sea floor
    gr = [(gx(0.25), gy(base)), (gx(0.25), gy(road_y)), (gx(0.40), gy(road_y)), (gx(0.52), gy(sea_y + 0.02)),
          (gx(0.66), gy(sea_y - 0.05)), (gx(0.97), gy(sea_y - 0.11)), (gx(0.97), gy(base))]
    hud.add_patch(Polygon(gr, facecolor=to_rgba("#A8865A", A), edgecolor=to_rgba("#0A0F18", A), linewidth=1.2,
                          zorder=11.2))
    # shallow sea over the gentle slope
    wa = [(gx(0.55), gy(sea_y)), (gx(0.97), gy(sea_y)), (gx(0.97), gy(sea_y - 0.11)), (gx(0.66), gy(sea_y - 0.05))]
    hud.add_patch(Polygon(wa, facecolor=to_rgba("#3F98A8", 0.85 * A), edgecolor="none", zorder=11.3))
    hud.plot([gx(0.55), gx(0.97)], [gy(sea_y), gy(sea_y)], color=to_rgba("#BFE6EE", A), linewidth=2.0, zorder=11.35)
    # the wall ran across the strip, from the mountain foot toward the water: in this cut, a low block along it
    hud.add_patch(Rectangle((gx(0.255), gy(road_y)), gx(0.395) - gx(0.255), 20 * S, facecolor=to_rgba("#D4A84F", A),
                            edgecolor=to_rgba("#0A0F18", A), linewidth=1.0, zorder=11.45))
    lab = dict(fontsize=30 * S / 1.39, family=fam, zorder=11.6, ha="center", va="center")
    hud.text(gx(0.13), gy(0.95), L.get("mountain", "MOUNTAIN"), color=to_rgba("#F5F3EE", A), fontweight="bold", **lab)
    hud.text(gx(0.325), gy(road_y + 0.33), L.get("strip", "THE STRIP, THE ROAD"), color=to_rgba("#F5F3EE", A),
             fontweight="bold", **lab)
    hud.text(gx(0.325), gy(road_y) + 40 * S, L.get("wall", "the wall across it"), color=to_rgba("#D4A84F", A),
             **dict(lab, fontsize=26 * S / 1.39))
    hud.text(gx(0.80), gy(sea_y + 0.10), L.get("sea", "SHALLOW SEA"), color=to_rgba("#BFE6EE", A), fontweight="bold",
             **lab)
    # the bracket over the strip and its width
    u = step("bracket")
    if u > 0.01:
        bx0, bx1, by = gx(0.25), gx(0.40), gy(road_y + 0.17)
        col = to_rgba("#F2C14E", A * u)
        hud.plot([bx0, bx0, bx1, bx1], [by - 14 * S, by, by, by - 14 * S], color=col, linewidth=3.0, zorder=11.7)
        hud.text((bx0 + bx1) / 2, by + 26 * S, c.get("width_label", ""), fontsize=36 * S / 1.39 * max(0.3, u),
                 color=col, ha="center", va="center", fontweight="bold", family=fam, zorder=11.7)
    # the marshy shore: reeds rise along the slope; a small boat rests at the water's edge
    u = step("shore")
    if u > 0.01:
        rng = np.random.default_rng(5)
        for j in range(22):
            f = rng.uniform(0.42, 0.62)
            yb = gy(road_y) - (gy(road_y) - gy(sea_y - 0.03)) * max(0.0, (f - 0.40) / 0.26)
            hh = rng.uniform(26, 48) * S * u
            hud.plot([gx(f), gx(f) + rng.uniform(-3, 3) * S], [yb, yb + hh], color=to_rgba("#8DB36A", A * u),
                     linewidth=2.0, zorder=11.5)
        hud.text(gx(0.53), gy(road_y + 0.16), L.get("marsh", "MARSH"), color=to_rgba("#B7D99A", A * u),
                 fontweight="bold", **lab)
        bxc, byc = gx(0.63), gy(sea_y) + 4 * S
        boat = [(bxc - 60 * S, byc + 16 * S), (bxc + 60 * S, byc + 16 * S), (bxc + 42 * S, byc - 6 * S),
                (bxc - 44 * S, byc - 6 * S)]
        hud.add_patch(Polygon(boat, facecolor=to_rgba("#6B4A2A", A * u), edgecolor=to_rgba("#F5F3EE", A * u),
                              linewidth=1.2, zorder=11.6))
    if c.get("note"):
        hud.text(x0 + w - 20 * S, y0 + 22 * S, c["note"], fontsize=22 * S / 1.39, color=to_rgba("#AEB4BB", A),
                 ha="right", va="center", style="italic", family=fam, zorder=11.6)


def _draw_travertine(hud, c, FW, FH, a, t, fonts=("DejaVu Sans",)):
    """Cue {"type": "diagram", "kind": "travertine", "at": word, "steps": {"steam", "stack", "label", "dock",
    "depth"}, "layers": n, "layer_sec", "labels": {"ground", "rock", "today", "springs", "mountain"}, "depth_label",
    "note"}: a cut through the middle gate (Thermopylae, Dec 2026). The mountain on the left, the hot springs at its
    foot, the ground of 480 BC low in the card (a dashed gold line). On "steam" the springs steam; on "stack" pale
    spring rock (travertine) builds up in layers over the old ground, spreading out from the springs, one layer
    every `layer_sec`, up to today's fields; on "label" the rock is named; on "depth" a bracket gives the depth from
    today's ground down to 480 BC; on "dock" the card shrinks to the right half so the map shows beside it. Never
    to scale (say so in `note`)."""
    from matplotlib.patches import FancyBboxPatch, Circle
    S = FH / 1080.0
    steps = c.get("_steps") or {}

    def step(key, lag=0.0, dur=0.6):
        return _smooth((t - float(steps.get(key, 1e9)) - lag) / dur)
    k = _smooth(t / 0.45)
    if k <= 0.01:
        return
    A = a * k
    fam = list(fonts)
    d = step("dock", dur=1.2)
    m = 1.0 - 0.36 * d                                          # docked: 64% size, on the right
    fm = max(0.84, m)                                           # type stays phone-readable when docked
    w, h = min(1500 * S, FW * 0.96) * m, 640 * S * m
    x0 = (FW - w) / 2 * (1 - d) + (FW - w - 60 * S) * d
    y0 = ((FH - h) / 2 + 30 * S) * (1 - d) + (FH - h) / 2 * d
    hud.add_patch(FancyBboxPatch((x0, y0), w, h, boxstyle=f"round,pad=0,rounding_size={12 * S}",
                                 facecolor=to_rgba("#0E151D", 0.9 * A), edgecolor=to_rgba("#F5F3EE", 0.35 * A),
                                 linewidth=1.0, zorder=11))
    L = c.get("labels", {})
    gx = lambda f: x0 + w * f                                  # noqa: E731
    gy = lambda f: y0 + h * f                                  # noqa: E731
    base, old, top, foot = 0.10, 0.30, 0.64, 0.16
    lab = dict(fontsize=30 * S * fm / 1.39, family=fam, zorder=11.6, ha="center", va="center", fontweight="bold")
    # the mountain
    mt = [(gx(0.02), gy(base)), (gx(0.02), gy(0.92)), (gx(0.08), gy(0.88)), (gx(0.13), gy(0.74)),
          (gx(foot), gy(top + 0.02)), (gx(foot), gy(base))]
    hud.add_patch(Polygon(mt, facecolor=to_rgba("#4E5A3C", A), edgecolor=to_rgba("#0A0F18", A), linewidth=1.2,
                          zorder=11.2))
    hud.text(gx(0.085), gy(0.96), L.get("mountain", "MOUNTAIN"), color=to_rgba("#F5F3EE", A), **lab)
    # the old ground (480 BC) and the sea floor beyond it
    hud.add_patch(Polygon([(gx(foot), gy(base)), (gx(foot), gy(old)), (gx(0.97), gy(old - 0.04)),
                           (gx(0.97), gy(base))], facecolor=to_rgba("#7A5E3C", A), edgecolor="none", zorder=11.15))
    # travertine layers on top of it, spreading from the springs
    n = int(c.get("layers", 6))
    lsec = float(c.get("layer_sec", 0.9))
    t_stack = t - float(steps.get("stack", 1e9))
    pre = float(c.get("pre_layers", 1))                         # a thin first crust already there at the start
    for j in range(n):
        u = 1.0 if j < pre else _smooth((t_stack - (j - pre) * lsec) / (lsec * 1.3))
        if u <= 0.01:
            continue
        ya, yb = old + (top - old) * j / n, old + (top - old) * (j + 1) / n
        reach = foot + (0.97 - foot) * u * (1.0 - 0.10 * j / n)
        shade = ("#E4DCC6", "#D6CCB2")[j % 2]
        hud.add_patch(Polygon([(gx(foot), gy(ya)), (gx(foot), gy(yb)), (gx(reach - 0.03), gy(yb - 0.012)),
                               (gx(reach), gy(ya))], facecolor=to_rgba(shade, A), edgecolor=to_rgba("#9C927A", A),
                              linewidth=0.8, zorder=11.25))
    done = _smooth((t_stack - (n - pre) * lsec) / 0.8)
    if done > 0.01:                                             # today's fields on top
        hud.plot([gx(foot), gx(0.97)], [gy(top), gy(top - 0.012)], color=to_rgba("#7A8F3A", A * done),
                 linewidth=6 * S * m, zorder=11.3, solid_capstyle="butt")
        hud.text(gx(0.83), gy(top + 0.07), L.get("today", "TODAY'S GROUND"), color=to_rgba("#B7D99A", A * done),
                 **lab)
    # the ground of 480 BC: a dashed gold line that stays visible under the rock
    hud.plot([gx(foot), gx(0.97)], [gy(old), gy(old - 0.04)], color=to_rgba("#F2C14E", A), linewidth=3.2 * S * m,
             linestyle=(0, (3, 2)), zorder=11.4)
    hud.text(gx(0.62), gy(old - 0.09), L.get("ground", "GROUND OF 480 BC"), color=to_rgba("#F2C14E", A), **lab)
    # the hot springs at the mountain foot, steaming
    sp = step("steam")
    sx, sy = gx(foot + 0.035), gy(old + (top - old) * min(1.0, max(pre / n, (t_stack / lsec + pre) / n)
                                                          if t_stack > 0 else pre / n)) + 4 * S
    hud.add_patch(Polygon([(sx - 34 * S * m, sy), (sx + 34 * S * m, sy), (sx + 22 * S * m, sy - 10 * S * m),
                           (sx - 22 * S * m, sy - 10 * S * m)], facecolor=to_rgba("#6FC3D0", A),
                          edgecolor="none", zorder=11.45))
    if sp > 0.01:
        for j in range(5):                                      # wisps rising and drifting, looping
            ph = ((t * 0.45) + j / 5) % 1.0
            yy = sy + (30 + 150 * ph) * S * m
            xx = sx + (j - 2) * 10 * S * m + 18 * math.sin(ph * 5 + j) * S * m
            hud.add_patch(Circle((xx, yy), (8 + 22 * ph) * S * m, facecolor=to_rgba("#E8EEF0", 0.35 * A * sp * (1 - ph)),
                                 edgecolor="none", zorder=11.5))
        hud.text(sx + 26 * S * m, sy + 210 * S * m, L.get("springs", "HOT SPRINGS"), color=to_rgba("#BFE6EE", A * sp),
                 **dict(lab, ha="left"))
    u = step("label")
    if u > 0.01:
        hud.text(gx(0.58), gy((old + top) / 2), L.get("rock", "TRAVERTINE (MOSTLY AFTER 480 BC)"),
                 color=to_rgba("#2A2116", A * u), **dict(lab, fontsize=lab["fontsize"] * (0.8 + 0.2 * u)))
    vw = c.get("viewer")                     # the eye line from Kolonos Hill (segment 6): today up, in 480 BC down
    if vw:
        vx = float(vw.get("x", 0.70))
        oy = lambda f: old - 0.04 * (f - foot) / (0.97 - foot)            # noqa: E731  old ground under x
        u = step("bank", dur=1.0)
        if u > 0.01:                         # the thick bank of spring rock toward the springs, above today's ground
            hud.add_patch(Polygon([(gx(foot), gy(top)), (gx(foot), gy(top + 0.17 * u)),
                                   (gx(foot + 0.12), gy(top + 0.16 * u)), (gx(foot + 0.22), gy(top + 0.10 * u)),
                                   (gx(0.50), gy(top))], facecolor=to_rgba("#DDD3BA", A),
                                  edgecolor=to_rgba("#9C927A", A), linewidth=0.8, zorder=11.27))
        hw = 0.075                           # Kolonos Hill: rock rising from the old ground, its top just above today's
        hud.add_patch(Polygon([(gx(vx - hw), gy(oy(vx - hw))), (gx(vx - 0.03), gy(top + 0.035)),
                               (gx(vx + 0.03), gy(top + 0.035)), (gx(vx + hw), gy(oy(vx + hw)))],
                              facecolor=to_rgba("#6A6153", A), edgecolor=to_rgba("#0A0F18", A), linewidth=1.0,
                              zorder=11.28))
        hud.text(gx(vx), gy(old + (top - old) * 0.45), L.get("hill", "KOLONOS\nHILL"), color=to_rgba("#F5F3EE", A),
                 **dict(lab, linespacing=1.0))
        px_, py_ = gx(vx), gy(top + 0.035)
        ph = 58 * S * fm                     # a standing figure
        hud.plot([px_, px_], [py_, py_ + ph * 0.62], color=to_rgba("#F5F3EE", A), linewidth=4 * S, zorder=11.6,
                 solid_capstyle="round")
        hud.plot([px_ - 9 * S, px_, px_ + 9 * S], [py_, py_ + ph * 0.3, py_], color=to_rgba("#F5F3EE", A),
                 linewidth=3.4 * S, zorder=11.6, solid_capstyle="round")
        hud.add_patch(Circle((px_, py_ + ph * 0.8), ph * 0.15, facecolor=to_rgba("#F5F3EE", A), edgecolor="none",
                             zorder=11.6))
        ex, ey = px_, py_ + ph * 0.8

        def sight(tx, ty, col, u, dashed, text, ha, lift=0.0):
            xe, ye = ex + (tx - ex) * u, ey + (ty - ey) * u
            kw = dict(linestyle=(0, (3, 2))) if dashed else {}
            hud.plot([ex, xe], [ey, ye], color=to_rgba(col, A), linewidth=3.4 * S, zorder=11.65,
                     path_effects=[pe.withStroke(linewidth=6.5 * S, foreground=to_rgba("#06090C", 0.6 * A))], **kw)
            if u > 0.95:
                hud.add_patch(Circle((tx, ty), 7 * S, facecolor=to_rgba(col, A), edgecolor="none", zorder=11.66))
                hud.text(tx + (14 if ha == "left" else -14) * S, ty + lift * S, text, color=to_rgba(col, A),
                         **dict(lab, ha=ha, zorder=11.7, bbox=dict(boxstyle="round,pad=0.25,rounding_size=0.2",
                                                                    facecolor=to_rgba("#0E151D", 0.75 * A),
                                                                    edgecolor="none")))
        u = step("eye", dur=0.9)
        if u > 0.01:
            sight(gx(foot + 0.10), gy(top + 0.155), "#F5F3EE", u, False, L.get("up", "TODAY: LOOK UP"), "left")
        u = step("down", dur=0.9)
        if u > 0.01:
            sight(gx(vx + 0.16), gy(oy(vx + 0.16)), "#F2C14E", u, True, L.get("down", "480 BC: LOOK DOWN"), "left",
                  lift=40)
    u = step("depth")
    if u > 0.01:                                                # today's ground down to the old one
        bx = gx(float(c.get("depth_x", 0.93)))
        col = to_rgba("#F5F3EE", A * u)
        yb_ = gy(old - 0.04 * (float(c.get("depth_x", 0.93)) - foot) / (0.97 - foot))
        hud.plot([bx - 12 * S, bx, bx, bx - 12 * S], [gy(top), gy(top), yb_, yb_],
                 color=col, linewidth=3.0, zorder=11.7)
        hud.text(bx - 22 * S, gy((old + top) / 2), c.get("depth_label", ""), color=col, ha="right", va="center",
                 fontsize=36 * S * fm / 1.39, fontweight="bold", family=fam, zorder=11.7,
                 bbox=dict(boxstyle="round,pad=0.3,rounding_size=0.2", facecolor=to_rgba("#0E151D", 0.8 * A * u),
                           edgecolor="none"))
    if c.get("note"):
        hud.text(x0 + w - 20 * S, y0 + 22 * S, c["note"], fontsize=22 * S * fm / 1.39, color=to_rgba("#AEB4BB", A),
                 ha="right", va="center", style="italic", family=fam, zorder=11.6)


def draw_diagram(hud, c, FW, FH, a, t, fonts=("DejaVu Sans",)):
    """Cue {"type": "diagram", "kind": "fireship", "at": word, "side": "right"|"left", "labels": [3 strings],
    "fire_at": seconds after the word (optional)}: a side view of Arrian's fire ship (2.19.1-2) built up part by
    part on a dark glass card: the hull tipped bow-up by ballast in the stern, brushwood and pitch heaped forward,
    two masts with yards at the bow and cauldrons hanging from them; then it catches fire. One part every 0.8 s."""
    from matplotlib.patches import FancyBboxPatch, Circle as _C
    if c.get("kind") == "core":
        return _draw_core(hud, c, FW, FH, a, t, fonts)
    if c.get("kind") == "pass_section":
        return _draw_pass_section(hud, c, FW, FH, a, t, fonts)
    if c.get("kind") == "travertine":
        return _draw_travertine(hud, c, FW, FH, a, t, fonts)
    if c.get("kind") == "mound_section":                  # Troy: the hill cut through (engine/mound.py)
        from engine.mound import draw_mound_section
        return draw_mound_section(hud, c, FW, FH, a, t, fonts)
    S = FH / 1080.0
    vertical = FH > FW
    if vertical:                       # a Short: the card fits the narrow frame and sits in the middle
        S = min(S, FW * 0.94 / 640)
    w, h = 640 * S, (460 if c.get("title") else 400) * S     # a title gets its own band at the top
    x0 = (FW - w - 70 * S) if c.get("side", "right") == "right" else 70 * S
    if vertical:
        x0 = (FW - w) / 2
    y0 = 300 * S
    k = _smooth(t / 0.4)
    if k <= 0.01:
        return
    A = a * k
    hud.add_patch(FancyBboxPatch((x0, y0), w, h, boxstyle=f"round,pad=0,rounding_size={12 * S}",
                                 facecolor=to_rgba("#0E151D", 0.86 * A), edgecolor=to_rgba("#F5F3EE", 0.35 * A),
                                 linewidth=1.0, zorder=11))
    # parts: one every 0.8 s, or each on its own word (cue "steps": {"hull", "heap", "rig", "ballast", "tip"},
    # resolved by engine/explainer.resolve into seconds after the card's own word)
    steps = c.get("_steps")
    order = ["hull", "ballast", "heap", "masts", "cauldrons"]

    def step(n):
        if steps:
            part, extra = order[int(n)], n - int(n)          # extra: a label follows its part
            key = {"masts": "rig", "cauldrons": "rig"}.get(part, part)
            lag = 0.5 if part == "cauldrons" else 0.0
            return _smooth((t - float(steps.get(key, 0.5)) - lag - extra) / 0.5)
        return _smooth((t - 0.5 - 0.8 * n) / 0.5)

    # the ship, tipped 9 degrees bow-up (bow to the right); with steps, it tips on its own word
    cx, cy = x0 + w * 0.48, y0 + 136 * S
    ang = math.radians(9) * (_smooth((t - float(steps["tip"])) / 1.2) if steps and "tip" in steps else 1.0)
    R = np.array([[math.cos(ang), -math.sin(ang)], [math.sin(ang), math.cos(ang)]])

    def P(pts):
        return np.asarray(pts, float) * S @ R.T + (cx, cy)

    # water line
    hud.plot([x0 + 20 * S, x0 + w - 20 * S], [cy - 6 * S, cy - 6 * S], color=to_rgba("#4F98D0", 0.8 * A),
             linewidth=2.0 * S, zorder=11.1)
    u = step(0)
    if u > 0:
        hull = P([(-230, 30), (215, 30), (250, 62), (200, -12), (-200, -12), (-245, 40)])
        hud.add_patch(Polygon(hull, facecolor=to_rgba("#6B4A2A", A * u), edgecolor=to_rgba("#F5F3EE", A * u),
                              linewidth=1.4, zorder=11.2))
    u = step(1)
    if u > 0:                                  # ballast stones in the stern
        for j, (bx, by) in enumerate([(-200, 2), (-175, 4), (-150, 2), (-188, 18), (-162, 18), (-137, 6)]):
            hud.add_patch(_C(P([(bx, by)])[0], 9 * S, facecolor=to_rgba("#9C8F7A", A * u),
                             edgecolor=to_rgba("#2A2119", A * u), linewidth=0.8, zorder=11.3))
    u = step(2)
    if u > 0:                                  # brushwood, pitch and sulphur heaped forward
        rng = np.random.default_rng(3)
        for j in range(26):
            bx, by = rng.uniform(-60, 170), rng.uniform(32, 70)
            q = P([(bx, by), (bx + rng.uniform(-28, 28), by + rng.uniform(4, 22))])
            hud.plot(q[:, 0], q[:, 1], color=to_rgba("#C9A27A", A * u), linewidth=2.2 * S, zorder=11.3,
                     solid_capstyle="round")
    u = step(3)
    if u > 0:                                  # two masts at the bow, each with a yard
        for mx in (120, 175):
            m = P([(mx, 30), (mx, 30 + 150 * u)])
            hud.plot(m[:, 0], m[:, 1], color=to_rgba("#E2C9A0", A), linewidth=3.0 * S, zorder=11.4)
            if u > 0.9:
                y_ = P([(mx - 50, 165), (mx + 50, 165)])
                hud.plot(y_[:, 0], y_[:, 1], color=to_rgba("#E2C9A0", A), linewidth=2.6 * S, zorder=11.4)
    u = step(4)
    if u > 0:                                  # cauldrons hung from the yard arms
        for mx in (120, 175):
            for sx in (-42, 42):
                top, pot = P([(mx + sx, 165)])[0], P([(mx + sx, 128)])[0]
                hud.plot([top[0], pot[0]], [top[1], pot[1]], color=to_rgba("#F5F3EE", 0.7 * A * u),
                         linewidth=1.0, zorder=11.4)
                hud.add_patch(_C(pot, 9 * S * u, facecolor=to_rgba("#2B2622", A * u),
                                 edgecolor=to_rgba("#F5F3EE", A * u), linewidth=1.0, zorder=11.45))
    if c.get("title"):                          # e.g. "A HORSE TRANSPORT", with the source as fine print
        hud.text(x0 + 24 * S, y0 + h - 24 * S, c["title"], fontsize=30 * S / 1.39, color=to_rgba("#F2C14E", A),
                 ha="left", va="top", family=list(fonts), zorder=11.6, fontweight="bold")
        hud.text(x0 + w - 20 * S, y0 + 14 * S, c.get("credit", "illustrative, after Arrian 2.19"),
                 fontsize=16 * S / 1.39, color=to_rgba("#F5F3EE", 0.6 * A), ha="right", va="bottom",
                 family=list(fonts), zorder=11.6)
    labels = c.get("labels", ["Stern weighed down", "Wood, pitch, sulphur", "Cauldrons on the yards"])
    spots = [((-235, -48), "left"), ((-60, 112), "center"), ((150, 205), "center")]   # heap label above the deck
    for n, (txt, ((lx, ly), ha)) in enumerate(zip(labels, spots)):
        u = step([1, 2, 4][n] + 0.4)
        if u > 0 and txt:
            p = P([(lx, ly)])[0]
            hud.text(p[0], p[1], txt, fontsize=24 * S / 1.39 * 1.0, color=to_rgba("#F5F3EE", A * u), ha=ha,
                     va="center", family=list(fonts), zorder=11.6, fontweight="semibold")
    if c.get("fire_at") is not None and t >= float(c["fire_at"]):
        from engine.motion_fx import draw_fire
        draw_fire(hud, P([(60, 70)])[0], t - float(c["fire_at"]), 0.8 * S, 90, "black", A, seed=1.3, z=11.5)
