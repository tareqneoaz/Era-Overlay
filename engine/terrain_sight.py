"""
Line of sight from a ridge crest, computed from the project's real elevation data (gis/elevation.npz).

  dead ground   story meta "sightlines": {"window": [lon0, lat0, lon1, lat1], "face": "west", "reach_m": 1200,
                "eye_m": 1.5}. The crest is the highest cell of each row inside the window (the "topographical
                crest", where the 1863 trenches sat). Rays are cast from every crest point over the face; a cell of
                the slope that no crest observer can see is dead ground. Saved once to gis/dead_ground.npz.
  profile       a slice across the ridge (beat "profile": {"from": [lon, lat], "to": [lon, lat]}): heights along the
                line, the topographical crest, the military crest (the highest point from which the whole slope
                below is visible), the crest's line of sight and the hidden stretch of slope.
Both describe the modern terrain; the film says so in its loss_note.
"""
import math
import os

import numpy as np

M_PER_DEG = 111320.0


def _load(gis_dir, name="elevation.npz"):
    d = np.load(os.path.join(gis_dir, name))
    elev, lons, lats = d["elevation"].astype(np.float32), d["lons"].astype(np.float64), d["lats"].astype(np.float64)
    if lats[0] > lats[-1]:                      # keep rows south -> north
        elev, lats = elev[::-1], lats[::-1]
    return elev, lons, lats


def sample(elev, lons, lats, pts):
    """Bilinear heights at (lon, lat) points."""
    pts = np.asarray(pts, float)
    fx = np.clip((pts[:, 0] - lons[0]) / (lons[1] - lons[0]), 0, len(lons) - 1.001)
    fy = np.clip((pts[:, 1] - lats[0]) / (lats[1] - lats[0]), 0, len(lats) - 1.001)
    x0, y0 = fx.astype(int), fy.astype(int)
    tx, ty = fx - x0, fy - y0
    return ((elev[y0, x0] * (1 - tx) + elev[y0, x0 + 1] * tx) * (1 - ty)
            + (elev[y0 + 1, x0] * (1 - tx) + elev[y0 + 1, x0 + 1] * tx) * ty)


def compute_dead_ground(gis_dir, cfg):
    """Visible / hidden mask of the ridge face (see module notes). Returns the dict saved to dead_ground.npz."""
    out = os.path.join(gis_dir, "dead_ground.npz")
    elev, lons, lats = _load(gis_dir)
    w = cfg["window"]
    reach, eye = float(cfg.get("reach_m", 1200)), float(cfg.get("eye_m", 1.5))
    side = -1 if cfg.get("face", "west") == "west" else 1
    mid = math.radians(float(np.mean(lats)))
    dx = abs(lons[1] - lons[0]) * M_PER_DEG * math.cos(mid)
    dy = abs(lats[1] - lats[0]) * M_PER_DEG
    rows = np.where((lats >= w[1]) & (lats <= w[3]))[0]
    cols = np.where((lons >= w[0]) & (lons <= w[2]))[0]
    crest = []
    for r in rows:
        c = cols[np.argmax(elev[r, cols])]
        crest.append((r, c))
    crest = np.array(crest)
    # a running median keeps the crest on the main spine (no jumps onto side spurs), then a light smoothing
    k = 7
    padded = np.pad(crest[:, 1], k, mode="edge")
    med = np.array([np.median(padded[i:i + 2 * k + 1]) for i in range(len(crest))])
    crest[:, 1] = np.round(np.convolve(np.pad(med, 3, mode="edge"), np.ones(7) / 7, "valid")).astype(int)

    visible = np.zeros(elev.shape, bool)
    n_steps = int(reach / min(dx, dy))
    dist = (np.arange(1, n_steps + 1) * min(dx, dy))[None, :]
    angs = np.radians(np.arange(-75, 76, 2.5)) + (math.pi if side < 0 else 0.0)
    ux, uy = np.cos(angs)[:, None], np.sin(angs)[:, None]
    for r, c in crest[::2]:
        z0 = elev[r, c] + eye
        cx = np.clip(np.round(c + ux * dist / dx).astype(int), 0, len(lons) - 1)
        cy = np.clip(np.round(r + uy * dist / dy).astype(int), 0, len(lats) - 1)
        z = elev[cy, cx]
        tan = (z - z0) / dist
        prev = np.maximum.accumulate(np.concatenate([np.full((len(angs), 1), -9.0), tan[:, :-1]], axis=1), axis=1)
        vis = tan >= prev - 1e-4
        visible[cy[vis], cx[vis]] = True

    # the face: cells on the chosen side of the crest, within reach, above the valley floor at that row
    face = np.zeros(elev.shape, bool)
    reach_c = int(reach / dx)
    for r, c in crest:
        lo, hi = (max(0, c - reach_c), c) if side < 0 else (c + 1, min(len(lons), c + reach_c))
        seg = elev[r, lo:hi]
        if seg.size == 0:
            continue
        floor = float(seg.min())
        top = float(elev[r, c])
        face[r, lo:hi] = seg > floor + 0.12 * (top - floor)
    dead = face & ~visible
    data = {"dead": dead, "lons": lons, "lats": lats,
            "crest": np.stack([lons[crest[:, 1]], lats[crest[:, 0]]], axis=1)}
    np.savez_compressed(out, **data)
    return data


def load_dead_ground(gis_dir):
    p = os.path.join(gis_dir, "dead_ground.npz")
    if not os.path.exists(p):
        return None
    d = np.load(p)
    return {k: d[k] for k in d.files}


def profile(gis_dir, a, b, n=360, eye=1.5):
    """Heights along a -> b (a on the attackers' side, b beyond the crest) and the sight analysis."""
    elev, lons, lats = _load(gis_dir)
    fine = os.path.join(gis_dir, "elevation_profile.npz")     # detailed grid of a small area (meta.profile_elevation)
    if os.path.exists(fine):
        e2, lo2, la2 = _load(gis_dir, "elevation_profile.npz")
        if all(lo2[0] <= p[0] <= lo2[-1] and la2[0] <= p[1] <= la2[-1] for p in (a, b)):
            elev, lons, lats = e2, lo2, la2
    t = np.linspace(0, 1, n)
    pts = np.stack([a[0] + (b[0] - a[0]) * t, a[1] + (b[1] - a[1]) * t], axis=1)
    mid = math.radians(a[1])
    seg = math.hypot((b[0] - a[0]) * M_PER_DEG * math.cos(mid), (b[1] - a[1]) * M_PER_DEG)
    d = t * seg
    z = sample(elev, lons, lats, pts)
    ic = int(np.argmax(z))                         # topographical crest
    ib = int(np.argmin(z[:ic + 1]))                # foot of the slope on the attackers' side

    def seen_from(i):
        z0 = z[i] + eye
        j = np.arange(i - 1, ib - 1, -1)
        tan = (z[j] - z0) / (d[i] - d[j])
        prev = np.maximum.accumulate(np.concatenate([[-9.0], tan[:-1]]))
        return j, tan >= prev - 1e-4

    j, vis = seen_from(ic)
    hidden = np.zeros(n, bool)
    hidden[j[~vis]] = True
    # military crest: the highest point below the crest from which every point down to the foot is visible
    im = None
    for i in range(ic - 1, ib, -1):
        jj, vv = seen_from(i)
        if vv.all():
            im = i
            break
    # the crest's line of sight: from the eye to the last point it sees before the first hidden stretch
    first_hidden = j[~vis][0] if (~vis).any() else None
    tangent = None
    if first_hidden is not None:
        k = np.where(j > first_hidden)[0]
        tangent = int(j[k[-1]]) if len(k) else None
    # hidden from the whole crest line (same test as the map's dead ground), when that has been computed
    dg = load_dead_ground(gis_dir)
    if dg is not None:
        fx = np.clip(np.round((pts[:, 0] - dg["lons"][0]) / (dg["lons"][1] - dg["lons"][0])).astype(int), 0, len(dg["lons"]) - 1)
        fy = np.clip(np.round((pts[:, 1] - dg["lats"][0]) / (dg["lats"][1] - dg["lats"][0])).astype(int), 0, len(dg["lats"]) - 1)
        hidden = dg["dead"][fy, fx].astype(bool)
        hidden[ic:] = False
    return {"d": d, "z": z, "crest": ic, "foot": ib, "military": im, "hidden": hidden, "tangent": tangent,
            "eye": eye, "length_m": seg}


_CACHE = {}


def cached(gis_dir, key, fn):
    k = (gis_dir, key)
    if k not in _CACHE:
        _CACHE[k] = fn()
    return _CACHE[k]
