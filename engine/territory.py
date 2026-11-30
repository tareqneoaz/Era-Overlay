"""
Era Overlay territory mode: who holds the ground, day by day, as a shaded area with a front line.

Data: VIINA (Zhukov & Ayers, University of Michigan), daily control status of every Ukrainian populated place
(GeoNames), a majority vote of DeepStateMap, ISW and Wikipedia maps, under the Open Database License (ODbL).
Each place owns a tessellated cell (data/viina/gn_UA_tess.geojson), so the cells tile the whole country.

  1. `build_daily(viina_dir)` (once, ~5 min): reads the yearly CSVs into data/viina/control_daily.npz:
     dates (D), geonameid (N), status (D x N uint8: 0 Ukraine, 1 contested, 2 Russia) and each cell's area.
  2. `build_grid(story, gis_dir)` (once per film): rasterises the cells over meta.territory.bbox into
     gis/territory_grid.npz (cell index per pixel, -1 outside Ukraine).
  3. `draw_territory(ax, view, when, palette)` (every frame): the held area for that moment. Between two days
     the shapes morph through their signed distance fields, so the front line glides instead of jumping.
  4. `share_series(...)`: share of Ukraine's area held by Russia per day (bottom-right sparkline).

Story keys: meta.territory = {bbox: [lon0, lat0, lon1, lat1], res: 0.01, label?, start: "2022-02-24"}.
Status 'CONTESTED' is drawn as a lighter band beside the held area.
"""
import json
import os
import zipfile
from datetime import date, datetime, timedelta

import numpy as np

VIINA_DIR = os.path.join("data", "viina")
DAILY = os.path.join(VIINA_DIR, "control_daily.npz")
CODES = {"UA": 0, "CONTESTED": 1, "RU": 2}


def _d(s):
    return date(int(s) // 10000, int(s) // 100 % 100, int(s) % 100)


def build_daily(viina_dir=VIINA_DIR, out=DAILY):
    """Yearly VIINA control CSVs -> one compact daily status table (forward-filled over missing days)."""
    import pandas as pd
    from shapely.geometry import shape

    with open(os.path.join(viina_dir, "gn_UA_tess.geojson"), encoding="utf-8") as f:
        feats = json.load(f)["features"]
    ids = np.array([int(ft["properties"]["geonameid"]) for ft in feats], dtype=np.int64)
    area = np.zeros(len(feats))
    for k, ft in enumerate(feats):
        g = shape(ft["geometry"])
        lat = g.centroid.y
        area[k] = g.area * np.cos(np.radians(lat)) * 111.32 ** 2        # km² (equal-area approximation)
    pos = {g: k for k, g in enumerate(ids)}

    # Memory-lean: one status table for 2022-01-01 .. 2030-12-31 filled chunk by chunk, trimmed afterwards
    base = date(2022, 1, 1)
    status = np.full(((date(2030, 12, 31) - base).days + 1, len(ids)), 255, dtype=np.uint8)
    lut = np.full(int(ids.max()) + 1, -1, dtype=np.int32)
    lut[ids] = np.arange(len(ids))
    seen = []
    for y in range(2022, 2031):
        zp = os.path.join(viina_dir, f"control_latest_{y}.zip")
        if not os.path.exists(zp):
            continue
        with zipfile.ZipFile(zp) as z:
            with z.open(z.namelist()[0]) as fh:
                for chunk in pd.read_csv(fh, usecols=["geonameid", "date", "status"], chunksize=1_500_000,
                                         dtype={"geonameid": np.int64, "date": np.int32, "status": "category"}):
                    g = chunk["geonameid"].to_numpy()
                    g_ok = g <= ids.max()
                    cells = np.where(g_ok, lut[np.where(g_ok, g, 0)], -1)
                    code = chunk["status"].astype(str).map(CODES).fillna(255).astype(np.uint8).to_numpy()
                    dts = chunk["date"].to_numpy()
                    ok = (cells >= 0) & (code != 255)
                    uniq, inv = np.unique(dts[ok], return_inverse=True)
                    di = np.array([(_d(v) - base).days for v in uniq], dtype=np.int32)
                    status[di[inv], cells[ok]] = code[ok]
                    seen += [int(uniq.min()), int(uniq.max())] if len(uniq) else []
                    del chunk
        print(f"  VIINA {y}: read", flush=True)
    d0, d1 = _d(min(seen)), _d(max(seen))
    status = status[(d0 - base).days:(d1 - base).days + 1].copy()
    days = status.shape[0]
    # carry each place's last known status over days without an update; places never reported count as Ukraine
    for t in range(1, days):
        miss = status[t] == 255
        status[t, miss] = status[t - 1, miss]
    status[status == 255] = 0
    np.savez_compressed(out, start=np.array([d0.toordinal()]), ids=ids, area=area, status=status)
    print(f"VIINA daily table: {days} days ({d0} to {d1}), {len(ids)} places -> {out}")
    return out


def build_grid(story, gis_dir, viina_dir=VIINA_DIR):
    """Cell index per pixel over meta.territory.bbox (resolution meta.territory.res degrees)."""
    from PIL import Image, ImageDraw

    cfg = story["meta"]["territory"]
    lon0, lat0, lon1, lat1 = cfg["bbox"]
    res = cfg.get("res", 0.01)
    W, H = int(round((lon1 - lon0) / res)), int(round((lat1 - lat0) / res))
    img = Image.new("I", (W, H), 0)
    dr = ImageDraw.Draw(img)
    daily = np.load(cfg.get("daily", DAILY))
    pos = {int(g): k for k, g in enumerate(daily["ids"])}
    with open(os.path.join(viina_dir, "gn_UA_tess.geojson"), encoding="utf-8") as f:
        feats = json.load(f)["features"]
    to_px = lambda x, y: ((x - lon0) / res, (lat1 - y) / res)
    for ft in feats:
        k = pos.get(int(ft["properties"]["geonameid"]))
        if k is None:
            continue
        geom = ft["geometry"]
        polys = geom["coordinates"] if geom["type"] == "MultiPolygon" else [geom["coordinates"]]
        for poly in polys:
            ring = [to_px(x, y) for x, y in poly[0]]
            if len(ring) >= 3:
                dr.polygon(ring, fill=k + 1)
    grid = np.asarray(img, dtype=np.int32)[::-1] - 1          # row 0 = southern edge (lat0), -1 = outside Ukraine
    out = os.path.join(gis_dir, "territory_grid.npz")
    np.savez_compressed(out, grid=grid, bbox=np.array([lon0, lat0, lon1, lat1]), res=np.array([res]))
    print(f"Territory grid {W}x{H} -> {out}")
    return out


class Territory:
    """Loaded once per worker; draws the held area for any moment."""

    def __init__(self, story, gis_dir):
        cfg = story["meta"]["territory"]
        daily = np.load(cfg.get("daily", DAILY))
        self.start = date.fromordinal(int(daily["start"][0]))
        self.status = daily["status"]
        self.area = daily["area"]
        g = np.load(os.path.join(gis_dir, "territory_grid.npz"))
        self.grid, self.bbox, self.res = g["grid"], g["bbox"], float(g["res"][0])
        self.cfg = cfg
        # before the full-scale invasion: what was already held on its eve (Crimea and parts of Donbas since 2014)
        first = (date.fromisoformat(cfg.get("start", "2022-02-24")) - self.start).days
        self.prewar = self.status[max(0, first - 1)] == 2
        # ever held by Russia up to each day: the ground Ukraine later retook shows as "retaken". Only ground held
        # for at least `retaken_min_days` days in a row counts (one-day flickers in the source maps are ignored).
        held = self.status == 2
        run = held.copy()
        for k in range(1, int(cfg.get("retaken_min_days", 7))):
            run[k:] &= held[:-k]
            run[:k] = False
        del held
        self.ever = np.maximum.accumulate(run, axis=0)
        del run
        # a map update describes the ground at the end of its day: 24 Feb's status is reached at midnight 24/25 Feb
        self.lag = float(cfg.get("lag_days", 1.0))
        self._cache = {}
        self._crop_cache = {}

    def day_index(self, when):
        if isinstance(when, datetime):
            f = (when - datetime.combine(self.start, datetime.min.time())).total_seconds() / 86400.0
        else:
            f = float((when - self.start).days)
        return min(max(f - self.lag, 0.0), self.status.shape[0] - 1.0)

    def share(self, when):
        """Share of Ukraine's area (cells, incl. Crimea) held by Russia at that moment, 0..1."""
        f = self.day_index(when)
        i = int(f)
        j = min(i + 1, self.status.shape[0] - 1)
        a = (self.area * (self.status[i] == 2)).sum()
        b = (self.area * (self.status[j] == 2)).sum()
        return float((a + (b - a) * (f - i)) / self.area.sum())

    def series(self, step=7):
        tot = self.area.sum()
        days = np.arange(0, self.status.shape[0], step)
        return [(self.start + timedelta(days=int(d)), float((self.area * (self.status[d] == 2)).sum() / tot)) for d in days]

    def _crop(self, view, margin=0.06):
        lon0, lat0, lon1, lat1 = self.bbox
        w, h = view[2] - view[0], view[3] - view[1]
        c0 = int(max(0, np.floor((view[0] - margin * w - lon0) / self.res)))
        c1 = int(min(self.grid.shape[1], np.ceil((view[2] + margin * w - lon0) / self.res)))
        r0 = int(max(0, np.floor((view[1] - margin * h - lat0) / self.res)))
        r1 = int(min(self.grid.shape[0], np.ceil((view[3] + margin * h - lat0) / self.res)))
        return r0, r1, c0, c1

    @staticmethod
    def _sdf(mask):
        """Signed distance in pixels: negative inside the mask, positive outside."""
        from scipy.ndimage import distance_transform_edt as edt
        if not mask.any():
            return np.full(mask.shape, 1e3, dtype=np.float32)
        if mask.all():
            return np.full(mask.shape, -1e3, dtype=np.float32)
        return (edt(~mask) - edt(mask)).astype(np.float32)

    def _static(self, r0, r1, c0, c1):
        """Per crop: Ukraine mask, its signed distance, the nearest inside pixel for every outside pixel."""
        from scipy.ndimage import distance_transform_edt as edt
        key = (r0, r1, c0, c1)
        if key not in self._crop_cache:
            if len(self._crop_cache) > 6:
                self._crop_cache.clear()
            idx = self.grid[r0:r1, c0:c1]
            inside = idx >= 0
            near = edt(~inside, return_distances=False, return_indices=True) if (~inside).any() else None
            self._crop_cache[key] = (np.where(inside, idx, 0), inside, self._sdf(inside), near)
        return self._crop_cache[key]

    def _cached(self, key, make):
        if key not in self._cache:
            if len(self._cache) > 40:
                self._cache.clear()
            self._cache[key] = make()
        return self._cache[key]

    def fields(self, view, when):
        """Smoothed signed distance fields (crop pixels) of held, held-or-contested, prewar and retaken ground.
        Outside Ukraine each field takes the value of the nearest Ukrainian pixel, so edges appear only where the
        two sides meet (never along the coast or the international border). Per-day fields are cached, so a frame
        only blends the two days around its moment."""
        from scipy.ndimage import gaussian_filter
        f = self.day_index(when)
        i = int(f)
        j = min(i + 1, self.status.shape[0] - 1)
        t = np.float32(f - i)
        r0, r1, c0, c1 = self._crop(view)
        if r1 <= r0 + 2 or c1 <= c0 + 2:
            return None
        crop = (r0, r1, c0, c1)
        cell, inside, inside_sd, near = self._static(*crop)
        extend = (lambda a: a[near[0], near[1]]) if near is not None else (lambda a: a)
        sm = lambda a: gaussian_filter(a, 0.8)
        out = {}
        for name, fn in (("held", lambda s: s == 2), ("front", lambda s: s >= 1)):
            sd = [self._cached((name, d) + crop, lambda d=d: sm(self._sdf(extend(fn(self.status[d])[cell])))) for d in (i, j)]
            out[name] = sd[0] + (sd[1] - sd[0]) * t
        out["prewar"] = self._cached(("prewar",) + crop, lambda: sm(self._sdf(extend(self.prewar[cell]))))
        out["retaken"] = self._cached(("retaken", j) + crop, lambda: sm(self._sdf(
            extend(self.ever[j][cell] & ~self.prewar[cell]) & ~extend(self.status[j][cell] == 2))))
        out["inside"] = inside_sd
        lon0, lat0 = self.bbox[0], self.bbox[1]
        out["extent"] = (lon0 + c0 * self.res, lon0 + c1 * self.res, lat0 + r0 * self.res, lat0 + r1 * self.res)
        return out


def _upsample(a, k, order=1):
    from scipy.ndimage import zoom
    # mode="nearest": the edge rows copy their neighbours (the default pads with 0, which is exactly the
    # front-line level, and drew a false straight line along the crop edge on a few frames)
    return zoom(a, k, order=order, mode="nearest") if k > 1.01 else a


def draw_territory(ax, terr, view, when, palette, px_w=1920, alpha=1.0):
    """Russian-held ground (with the ground held before 24 Feb 2022 a shade deeper), the contested band,
    ground Ukraine retook (faint blue), and the front line as a crisp red edge. Drawn under towns and arrows."""
    import matplotlib.patheffects as pe
    from matplotlib.colors import to_rgb

    fl = terr.fields(view, when)
    if fl is None or alpha <= 0.01:
        return
    ext = fl["extent"]
    Hc, Wc = fl["held"].shape
    # only the part of the crop that has any shading is blended (most of the country is plain Ukraine-held land)
    act = (np.minimum(np.minimum(fl["held"], fl["front"]), fl["retaken"]) < 2.0) & (fl["inside"] < 2.0)
    if not act.any():
        return
    rows, cols = np.where(act.any(axis=1))[0], np.where(act.any(axis=0))[0]
    q0, q1 = max(0, rows[0] - 3), min(Hc, rows[-1] + 4)
    p0, p1 = max(0, cols[0] - 3), min(Wc, cols[-1] + 4)
    sl = (slice(q0, q1), slice(p0, p1))
    cw = (ext[1] - ext[0]) / Wc
    ch = (ext[3] - ext[2]) / Hc
    ext = (ext[0] + p0 * cw, ext[0] + p1 * cw, ext[2] + q0 * ch, ext[2] + q1 * ch)
    # pixels of the crop on screen: upsample the distance fields so edges stay smooth in close-ups
    on_screen = px_w * (ext[1] - ext[0]) / (view[2] - view[0])
    k = min(8.0, max(1.0, on_screen / max(1, p1 - p0) / 1.5))
    up = lambda name: _upsample(fl[name][sl], k)
    held, front, prewar, retaken, ins_sd = up("held"), up("front"), up("prewar"), up("retaken"), up("inside")
    kk = np.float32(k / 1.2)
    aa = lambda sd: np.clip(np.float32(0.5) - sd * kk, 0.0, 1.0)      # ~1 screen pixel soft edge
    inside = aa(ins_sd)
    a_held = aa(held) * inside
    a_front = aa(front) * inside
    a_pre = aa(prewar)
    f32 = lambda c: np.array(to_rgb(c), dtype=np.float32)
    red, deep, blue = (f32(palette.get("territory_color", "#F0473E")), f32(palette.get("territory_deep", "#5E0F0C")),
                       f32(palette.get("territory_retaken", "#5B8FE8")))
    # the layers barely overlap (retaken | contested band | held), so a single weighted mix is exact enough
    w_ret = aa(retaken) * (1 - a_front) * inside * np.float32(palette.get("territory_retaken_alpha", 0.24))
    w_con = np.clip(a_front - a_held, 0, 1) * np.float32(palette.get("territory_contested_alpha", 0.22))
    w_new = a_held * (1 - a_pre) * np.float32(palette.get("territory_alpha", 0.36))
    w_old = a_held * a_pre * np.float32(palette.get("territory_deep_alpha", 0.60))
    acc = np.minimum(1.0, w_ret + w_con + w_new + w_old)
    tot = np.maximum(w_ret + w_con + w_new + w_old, 1e-4)
    rgba = np.empty(held.shape + (4,), dtype=np.float32)
    for c in range(3):
        rgba[..., c] = (blue[c] * w_ret + red[c] * (w_con + w_new) + deep[c] * w_old) / tot
    rgba[..., 3] = acc * np.float32(alpha)
    ax.imshow(rgba, extent=ext, origin="lower", interpolation="bilinear", zorder=3.4, aspect="auto")

    # the front line itself: crisp red edge with a dark casing (only where the held ground meets Ukraine-held land)
    H, W = held.shape
    ys = np.linspace(ext[2], ext[3], H)
    xs = np.linspace(ext[0], ext[1], W)
    # the line runs only inside Ukraine: masked outside, so it never traces the coast, the border or the sea
    held_m = np.ma.masked_where(ins_sd > 0.35, held)
    lw = palette.get("front_lw", 2.4)
    cs = ax.contour(xs, ys, held_m, levels=[0.0], colors=[palette.get("front_color", "#FF5A4E")], linewidths=lw,
                    zorder=3.6, alpha=alpha)
    cs.set_path_effects([pe.Stroke(linewidth=lw + 2.2, foreground="#2A0A08", alpha=0.65 * alpha), pe.Normal()])


if __name__ == "__main__":
    import argparse
    ap = argparse.ArgumentParser()
    ap.add_argument("--daily", action="store_true", help="build data/viina/control_daily.npz from the VIINA CSVs")
    ap.add_argument("--project", help="build gis/territory_grid.npz for a project")
    a = ap.parse_args()
    if a.daily:
        build_daily()
    if a.project:
        p = os.path.join("projects", a.project)
        build_grid(json.load(open(os.path.join(p, "story.json"), encoding="utf-8")), os.path.join(p, "gis"))
